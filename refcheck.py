#!/usr/bin/env python3
"""Reference checker: existence (Crossref, OpenAlex, Semantic Scholar, Open Library for books),
retraction status, and APA 7 formatting heuristics. Output: .xlsx beside the input file.
Usage: python refcheck.py paper.docx [-o out.xlsx] [--email you@school.edu] [--s2key KEY] [--oakey KEY]
Input: .docx (reads between "References" heading and "Appendices"), .txt, or .csv.
Requires: pip install requests openpyxl python-docx   (Python 3.8+)
"""
import os, re, sys, time, argparse, difflib, html
from urllib.parse import quote
import requests
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment

DEFAULT_EMAIL = ''
S2F = 'title,year,authors,externalIds,venue'
DOI_RE = re.compile(r'10\.\d{4,9}/[^\s"<>]+', re.I)
YEAR_RE = re.compile(r'\((\d{4}[a-z]?|n\.d\.)(?:,\s*[A-Za-z]+\.?(?:\s*\d{1,2})?)?\)')

def load_docx_refs(path):
    from docx import Document
    paras = list(Document(path).paragraphs)
    ref_head = re.compile(r'^\s*(references?|reference list)\s*:?\s*$', re.I)
    app_head = re.compile(r'^\s*appendi(?:ces|x)(?:\s+[A-Z0-9][\w.\-]*)?(?:\s*[:.\-–—]\s*.*)?\s*$', re.I)
    start = None
    for i, p in enumerate(paras):
        if ref_head.match(p.text):
            start = i
    if start is None:
        sys.exit('No "References" heading found in the document.')
    refs = []
    for p in paras[start + 1:]:
        t = re.sub(r'\s+', ' ', p.text).strip()
        if not t: continue
        if app_head.match(t) and len(t) < 80: break
        refs.append(t)
    if not refs:
        sys.exit('"References" heading found, but no reference lines follow it.')
    print('Found %d reference lines.' % len(refs))
    return refs

def load_refs(path):
    if path.lower().endswith('.docx'):
        return load_docx_refs(path)
    if path.lower().endswith('.csv'):
        import csv
        return [r[0].strip() for r in csv.reader(open(path, encoding='utf-8')) if r and r[0].strip()]
    txt = open(path, encoding='utf-8').read().strip()
    blocks = re.split(r'\n\s*\n', txt)
    if len(blocks) == 1:
        blocks = txt.split('\n')
    return [re.sub(r'\s+', ' ', b).strip() for b in blocks if b.strip()]

def norm(s):
    return re.sub(r'[^a-z0-9 ]', '', html.unescape(s or '').lower()).strip()

def sim(a, b):
    return difflib.SequenceMatcher(None, norm(a), norm(b)).ratio()

def parse_ref(ref):
    d = {}
    m = DOI_RE.search(ref)
    d['doi'] = m.group(0).rstrip('.,;)') if m else None
    y = YEAR_RE.search(ref)
    d['year'] = y.group(1) if y else None
    d['first_author'] = ref.split(',')[0].strip() if ',' in ref else ref.split()[0]
    title = None
    if y:
        after = ref[y.end():].lstrip('. ').strip()
        title = re.split(r'(?<=[a-z0-9\)\?!])\.\s', after, 1)[0] if after else None
    d['title'] = title
    return d

class Client:
    def __init__(self, email=DEFAULT_EMAIL, s2key=None, oakey=None):
        self.email = email or DEFAULT_EMAIL
        self.s2key = s2key
        self.oakey = oakey
        self.s = requests.Session()
        self.s.headers['User-Agent'] = 'refcheck/1.2 (mailto:%s) python-requests' % self.email
        self.s.headers['Accept'] = 'application/json'
    def _fetch(self, url, params, headers=None, tries=3):
        for i in range(tries):
            try:
                r = self.s.get(url, params=params, headers=headers or {}, timeout=30)
                if r.status_code == 200: return r.json()
                if r.status_code == 404: return None
                if r.status_code in (429, 503):
                    try: wait = float(r.headers.get('Retry-After', 2 * (i + 1)))
                    except ValueError: wait = 2 * (i + 1)
                    time.sleep(min(wait, 30))
            except (requests.RequestException, ValueError):
                time.sleep(2)
        return None
    def get(self, url, **params):
        params.setdefault('mailto', self.email)
        if self.oakey and 'openalex.org' in url: params['api_key'] = self.oakey
        return self._fetch(url, params)
    def s2_get(self, url, **params):
        h = {'x-api-key': self.s2key} if self.s2key else {}
        return self._fetch(url, params, h, tries=4)
    def s2_doi(self, doi):
        time.sleep(1.1 if self.s2key else 3)
        return self.s2_get('https://api.semanticscholar.org/graph/v1/paper/DOI:' + doi, fields=S2F)
    def s2_search(self, title):
        time.sleep(1.1 if self.s2key else 3)
        j = self.s2_get('https://api.semanticscholar.org/graph/v1/paper/search', query=title[:250], limit=3, fields=S2F)
        return j.get('data', []) if j else []
    def crossref_doi(self, doi):
        j = self.get('https://api.crossref.org/works/' + quote(doi, safe='/'))
        return j['message'] if j else None
    def crossref_search(self, ref):
        j = self.get('https://api.crossref.org/works', **{'query.bibliographic': ref[:300], 'rows': 3})
        return j['message']['items'] if j else []
    def openalex_doi(self, doi):
        return self.get('https://api.openalex.org/works/https://doi.org/' + doi)
    def openalex_search(self, title):
        j = self.get('https://api.openalex.org/works', search=title[:250], **{'per-page': 3})
        return j.get('results', []) if j else []

def cr_summary(it):
    title = (it.get('title') or [''])[0]
    yr = None
    for k in ('issued', 'published-print', 'published-online'):
        try:
            yr = it[k]['date-parts'][0][0]; break
        except Exception: pass
    au = [a.get('family', '') for a in it.get('author', [])]
    return title, yr, au

def retraction_flags(it, oa=None):
    flags = []
    title = (it.get('title') or [''])[0] if it else ''
    if re.match(r'\s*(retracted|withdrawn)', title, re.I): flags.append('Title marked retracted/withdrawn')
    for u in (it or {}).get('updated-by', []) or []:
        t = (u.get('type') or u.get('label') or '').lower()
        if any(x in t for x in ('retraction', 'withdrawal', 'expression_of_concern', 'expression of concern', 'correction', 'erratum')):
            flags.append("Crossref update: %s (%s)" % (t, u.get('DOI', '')))
    if oa and oa.get('is_retracted'): flags.append('OpenAlex: is_retracted = true')
    return flags

def find_match_core(c, ref, p):
    notes = []
    if p['doi']:
        it = c.crossref_doi(p['doi'])
        if it:
            t, y, au = cr_summary(it)
            conf = sim(t, p['title'] or ref) if p['title'] else 0.7
            oa = c.openalex_doi(p['doi'])
            return dict(found=True, title=t, year=y, authors=au, doi=it.get('DOI'), conf=conf,
                        flags=retraction_flags(it, oa), notes=notes, src='Crossref DOI')
        oa = c.openalex_doi(p['doi'])
        if oa and oa.get('title'):
            return dict(found=True, title=oa['title'], year=oa.get('publication_year'),
                        authors=[(a['author']['display_name'].split()[-1]) for a in oa.get('authorships', [])],
                        doi=p['doi'], conf=0.7, flags=retraction_flags({}, oa), notes=notes, src='OpenAlex DOI')
        notes.append('DOI does not resolve in Crossref/OpenAlex (may be a typo or fabricated)')
    best = None
    for it in c.crossref_search(ref):
        t, y, au = cr_summary(it)
        score = sim(t, p['title']) if p['title'] else sim(t, ref)
        if p['year'] and y and str(y) != p['year'][:4]: score -= 0.05
        if au and norm(p['first_author']) and norm(p['first_author']) not in [norm(a) for a in au]: score -= 0.1
        if not best or score > best[0]: best = (score, it, t, y, au)
    if best and best[0] >= 0.6:
        score, it, t, y, au = best
        oa = c.openalex_doi(it['DOI']) if it.get('DOI') else None
        return dict(found=True, title=t, year=y, authors=au, doi=it.get('DOI'), conf=score,
                    flags=retraction_flags(it, oa), notes=notes, src='Crossref search')
    if p['title']:
        for r in c.openalex_search(p['title']):
            if sim(r.get('title'), p['title']) >= 0.85:
                return dict(found=True, title=r['title'], year=r.get('publication_year'),
                            authors=[a['author']['display_name'].split()[-1] for a in r.get('authorships', [])],
                            doi=(r.get('doi') or '').replace('https://doi.org/', '') or None, conf=sim(r['title'], p['title']),
                            flags=retraction_flags({}, r), notes=notes, src='OpenAlex search')
    return dict(found=False, conf=best[0] if best else 0, notes=notes, flags=[], src='none',
                title=best[2] if best else '', year=best[3] if best else '', authors=best[4] if best else [],
                doi=best[1].get('DOI') if best else '')

def s2_check(c, ref, p):
    paper = None
    if p['doi']:
        paper = c.s2_doi(p['doi'])
    if not paper and p['title']:
        best = None
        for r in c.s2_search(p['title']):
            sc = sim(r.get('title'), p['title'])
            if p['year'] and r.get('year') and str(r['year']) != p['year'][:4]: sc -= 0.05
            if not best or sc > best[0]: best = (sc, r)
        if best and best[0] >= 0.85: paper = best[1]
    if paper:
        return paper, "Found: %s (%s)" % (paper.get('title', ''), paper.get('year', ''))
    return None, 'Not found in Semantic Scholar'

def book_check(c, p):
    if not p['title']: return None
    j = c.get('https://openlibrary.org/search.json', title=p['title'], author=p['first_author'],
              fields='title,author_name,first_publish_year', limit=5)
    best = None
    for d in (j or {}).get('docs', []):
        sc = sim(d.get('title'), p['title'])
        if norm(p['first_author']) in norm(' '.join(d.get('author_name', []))): sc += 0.05
        if not best or sc > best[0]: best = (sc, d)
    return best[1] if best and best[0] >= 0.85 else None

def find_match(c, ref, p):
    rec = find_match_core(c, ref, p)
    paper, note = s2_check(c, ref, p)
    rec['s2'] = note
    if paper and not rec['found']:
        ext = paper.get('externalIds') or {}
        rec.update(found=True, title=paper.get('title', ''), year=paper.get('year'),
                   authors=[(a.get('name') or '').split()[-1] for a in paper.get('authors', []) if a.get('name')],
                   doi=ext.get('DOI'), conf=sim(paper.get('title'), p['title'] or ref), src='Semantic Scholar')
        rec['notes'].append('Not in Crossref/OpenAlex; found only in Semantic Scholar')
    elif not paper and rec['found']:
        rec['notes'].append('Not found in Semantic Scholar (found elsewhere; low concern for books, reports, new papers)')
    if not rec['found'] and not p['doi']:
        b = book_check(c, p)
        if b:
            rec.update(found=True, title=b['title'], year=None, doi=None, src='Open Library',
                       authors=[a.split()[-1] for a in b.get('author_name', [])],
                       conf=sim(b['title'], p['title']))
            rec['notes'].append('Matched a book record in Open Library; confirm edition and publisher')
    if p['title'] and (not rec['found'] or rec['src'] == 'Open Library'):
        rec['notes'].append('Verify in WorldCat: https://search.worldcat.org/search?q=' + quote(p['title']))
    return rec

def apa_check(ref, p, rec=None):
    issues = []
    if not re.match(r"^[A-Z][^\s,]*(?:[\s-][A-Za-z'’\-]+)*,\s(?:[A-Z]\.(?:\s?[A-Z]\.)*|[A-Z][a-z]+)", ref) and not ref.startswith(('U.S.', 'World ', 'American ')):
        issues.append('Author format: expected "Surname, F. M."')
    if not YEAR_RE.search(ref): issues.append('Missing year in parentheses, e.g., (2020).')
    else:
        if not re.search(r'\((?:\d{4}[a-z]?|n\.d\.)[^)]*\)\.', ref): issues.append('Period needed after year parenthesis: (2020).')
        pre = ref[:YEAR_RE.search(ref).start()]
        if ' and ' in pre and '&' not in pre: issues.append('Use "&" (not "and") before final author')
        if re.search(r'[^,]\s&', pre) and pre.count(',') >= 2 and ', &' not in pre: issues.append('Add comma before "&" in multi-author list')
        if 'et al' in pre: issues.append('Do not use "et al." in reference list (list up to 20 authors)')
        if re.search(r'\b[A-Z][a-z]+,\s[A-Z][a-z]{2,}\b', pre): issues.append('Given names should be initials')
    if re.search(r'\bdoi:\s?|\bDOI:\s?|dx\.doi\.org', ref, re.I) and not re.search(r'https://doi\.org/', ref):
        issues.append('DOI should be formatted as https://doi.org/xxxx')
    elif re.search(r'http://doi\.org', ref): issues.append('Use https:// for DOI link')
    if p['doi'] and not re.search(r'https://doi\.org/', ref): issues.append('DOI present but not as https://doi.org/ link')
    if not p['doi'] and rec and rec.get('doi'): issues.append("No DOI listed; one exists: https://doi.org/%s" % rec['doi'])
    if re.search(r'Retrieved from\s+https?://(?:dx\.)?doi', ref, re.I): issues.append('Remove "Retrieved from" before DOI')
    if re.search(r'Retrieved [A-Z][a-z]+ \d', ref) and p['doi']: issues.append('Retrieval date not needed for DOI sources')
    if not ref.rstrip().endswith(('.', ')')) and not DOI_RE.search(ref[-60:]): issues.append('Reference should end with period or DOI/URL')
    t = p['title']
    if t:
        words = re.findall(r"[A-Za-z][A-Za-z'\-]*", t)
        caps = [w for w in words[1:] if w[0].isupper() and w.upper() != w and w.lower() not in ('i',)]
        if len(words) > 4 and len(caps) / max(1, len(words) - 1) > 0.5:
            issues.append('Article title appears Title Case; APA uses sentence case')
    if re.search(r'\b(pp\.|pages)\s*\d', ref): issues.append('Omit "pp." in journal article page ranges')
    if re.search(r'\d+\s*-\s*\d+', ref) and not re.search(r'\d+[–]\d+', ref) and not re.search(r'doi\.org', ref[:ref.find('10.')] if '10.' in ref else ref):
        issues.append('Use en dash (–) for page ranges')
    if rec and rec.get('found'):
        if p['year'] and rec.get('year') and p['year'][:4].isdigit() and str(rec['year']) != p['year'][:4]:
            issues.append("Year differs from database record (%s)" % rec['year'])
        if rec['authors'] and norm(p['first_author']) not in [norm(a) for a in rec['authors']]:
            issues.append("First author not found in record authors (%s...)" % ', '.join(rec['authors'][:3]))
    return issues

def classify(rec, apa):
    if not rec['found']: return 'Not found'
    if rec['flags'] or rec['conf'] < 0.8: return 'Questionable'
    return 'Verified' if not apa else 'Verified – format fixes'

def check_reference(c, i, ref):
    p = parse_ref(ref); rec = find_match(c, ref, p); apa = apa_check(ref, p, rec)
    status = classify(rec, apa)
    notes = list(rec['notes'])
    if rec['found'] and rec['conf'] < 0.8: notes.append('Weak match to database record; may be inaccurate or fabricated')
    if not rec['found'] and rec.get('title'): notes.append('Closest (rejected) candidate shown')
    return [i, ref, status, '; '.join(rec['flags']), '; '.join(notes), round(rec['conf'], 2), rec.get('title'),
            rec.get('year'), rec.get('doi'), rec['src'], '; '.join(apa), 'Yes' if apa else 'No', rec.get('s2', '')]

def write_xlsx(rows, path):
    wb = Workbook()
    hdr = ['#', 'Reference (as submitted)', 'Status', 'Retraction / integrity flags', 'Existence notes', 'Match confidence',
           'Matched title', 'Matched year', 'Matched DOI', 'Source', 'APA formatting issues', 'Needs format revision?', 'Semantic Scholar check']
    fills = {'Not found': 'F8CBAD', 'Questionable': 'FFE699', 'Verified – format fixes': 'DDEBF7', 'Verified': 'C6E0B4'}
    def sheet(ws, data):
        ws.append(hdr)
        for c in ws[1]: c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='305496')
        for r in data:
            ws.append(r)
            ws.cell(ws.max_row, 3).fill = PatternFill('solid', fgColor=fills[r[2]])
        for col, w in zip('ABCDEFGHIJKLM', [5, 70, 20, 40, 40, 11, 50, 11, 30, 16, 60, 14, 40]): ws.column_dimensions[col].width = w
        for row in ws.iter_rows(min_row=2):
            for c in row: c.alignment = Alignment(wrap_text=True, vertical='top')
        ws.freeze_panes = 'C2'; ws.auto_filter.ref = ws.dimensions
    ws = wb.active; ws.title = 'All references'; sheet(ws, rows)
    for name, f in [('Not found', lambda r: r[2] == 'Not found'),
                    ('Questionable', lambda r: r[2] == 'Questionable'),
                    ('Format revision', lambda r: r[11] == 'Yes')]:
        sheet(wb.create_sheet(name), [r for r in rows if f(r)])
    s = wb.create_sheet('Summary')
    for k, v in [('Total', len(rows))] + [(k, sum(r[2] == k for r in rows)) for k in fills] + [('Need format revision', sum(r[11] == 'Yes' for r in rows))]:
        s.append([k, v])
    s.append([]); s.append(['Note: automated screening only. Confirm flagged items manually (Retraction Watch, publisher page). APA checks are heuristic and cannot see italics.'])
    wb.save(path)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('input')
    ap.add_argument('-o', '--output', default=None, help='default: <input name>_reference_check.xlsx beside the input file')
    ap.add_argument('--email', default=DEFAULT_EMAIL, help='contact email for API etiquette')
    ap.add_argument('--s2key', default=None, help='optional Semantic Scholar API key (recommended)')
    ap.add_argument('--oakey', default=None, help='optional OpenAlex API key')
    a = ap.parse_args()
    if not a.output:
        a.output = os.path.splitext(a.input)[0] + '_reference_check.xlsx'
    c = Client(a.email, a.s2key, a.oakey); refs = load_refs(a.input); rows = []
    for i, ref in enumerate(refs, 1):
        row = check_reference(c, i, ref); rows.append(row)
        print('[%d/%d] %s' % (i, len(refs), row[2])); time.sleep(0.2)
    write_xlsx(rows, a.output); print('Saved', a.output)

if __name__ == '__main__':
    main()
