# Interpreting your RefCheck spreadsheet

This guide explains how to read the Excel report RefCheck creates. For installing and running RefCheck, see the project [README](README.md).

## The main idea

RefCheck compares each reference with records in Crossref, OpenAlex, Semantic Scholar and Open Library. A result describes how well your reference matches a database record. It does not say whether the source is good, and it does not prove a reference is fake. "Not found" means RefCheck could not match it, which has many innocent causes.

## Where to start

1. Open the tab named Summary to see the totals.
2. Review the Not found tab.
3. Review the Questionable tab.
4. Review the Format revision tab last.
5. Use the All references tab if you want to see everything in the order of your paper.

Each tab has filter buttons in the header row. The header row and the first two columns stay in place as you scroll.

## The four statuses

The Status column uses words, and the cell is also color-filled. The words are the reliable signal, because color alone can be hard to see.

- **Verified** (green fill): a close match was found, with no retraction flags and no formatting problems detected.
- **Verified – format fixes** (light blue fill): a close match was found, but the formatting checks flagged something.
- **Questionable** (yellow fill): a match was found, but it is weak, or the record carries a retraction, correction or concern notice.
- **Not found** (orange fill): no database record matched well enough.

## The columns

| Column | What it tells you |
|---|---|
| # | The reference's position in your list. |
| Reference (as submitted) | Your text, exactly as RefCheck read it.|
| Status | One of the four statuses above. |
| Retraction / integrity flags | Notices found on the matched record. Blank means none were found. |
| Existence notes | Plain-language comments about how the match was made. |
| Match confidence | A similarity score from 0 to 1 between your title and the matched title. |
| Matched title, Matched year, Matched DOI | The record RefCheck found. |
| Source | Which database supplied the match. |
| APA formatting issues | A list of possible APA 7 problems. |
| Needs format revision? | Yes or No. |
| Semantic Scholar check | Whether Semantic Scholar also has the paper. |

## Reading match confidence

- **0.80 or higher:** the titles are very similar. This is the normal range for a correct match.
- **0.60 to 0.79:** RefCheck accepted the match, but the status becomes Questionable. Compare your reference with the matched title, year and authors yourself.
- **Exactly 0.70 on a DOI match:** RefCheck found the DOI but could not read a title from your reference, so it used a fixed score. The reference is marked Questionable. This usually means the title is hard to pick out of your reference. Check the match by eye.
- **0 or very low on a Not found row:** nothing close existed.

On a Not found row, the matched title, year and DOI show the closest candidate that RefCheck rejected. Do not treat that as a match. It is shown only so you can see what the search considered.

## Reading the Source column

- **Crossref DOI** or **OpenAlex DOI:** RefCheck looked up the DOI in your reference directly. This is the strongest kind of match.
- **Crossref search** or **OpenAlex search:** RefCheck searched by title and author. This is reliable but less certain than a DOI match.
- **Semantic Scholar:** found only there, and not in Crossref or OpenAlex.
- **Open Library:** matched a book record. Confirm the edition and publisher.
- **none:** no match was found.

## Retraction and integrity flags

A flag in this column always needs a human decision. RefCheck reports three kinds:

- **Title marked retracted/withdrawn:** the title itself starts with "Retracted" or "Withdrawn".
- **Crossref update:** the record has a linked notice, such as a retraction, withdrawal, expression of concern, correction or erratum. Corrections and errata are usually minor. Retractions and expressions of concern are not.
- **OpenAlex: is_retracted = true:** OpenAlex marks the work as retracted.

Open the notice at the publisher's page or in the Retraction Watch database. Then decide whether the reference can stay. A correction alone is often fine to keep.

## Reading Existence notes

- **DOI does not resolve in Crossref/OpenAlex:** the DOI in your reference may have a typo, or it may be fabricated. Test it in a browser.
- **Not in Crossref/OpenAlex; found only in Semantic Scholar:** the paper probably exists, but a second database does not list it.
- **Not found in Semantic Scholar (found elsewhere):** low concern. Books, reports and very new papers are often missing there.
- **Matched a book record in Open Library; confirm edition and publisher:** the book exists, but details may differ from yours.
- **Verify in WorldCat:** a search link is included. Use it for books and other items outside journal databases.
- **Weak match to database record; may be inaccurate or fabricated:** your reference resembles a real record, but not closely. Compare title, authors and year by hand.
- **Closest (rejected) candidate shown:** see the note on Not found rows above.

## Reading APA formatting issues

These are heuristic checks, and RefCheck cannot see italics. Treat them as suggestions, and check each against the APA 7 manual or your style guide.

Most items are about style: author names, ampersands, periods, DOI format, sentence-case titles, en dashes in page ranges, and "Retrieved from" before a DOI.

Two items are different, because they can reveal a wrong match instead of a formatting error:

- **Year differs from database record:** your year does not match the matched record. This can mean a typo in your reference. It can also mean RefCheck matched the wrong paper.
- **First author not found in record authors:** the first author in your reference is not among the matched record's authors. Check this carefully, because it is a common sign of a mismatch or a fabricated reference.

One more item gives advice: **No DOI listed; one exists** shows the DOI that RefCheck found. Check that the match is right before you add that DOI to your reference.

## Common situations

- **Not found, and it is a book, report, thesis, website or older work:** often normal. Check your library catalog or WorldCat.
- **Not found, and it is a recent journal article with a DOI:** test the DOI in a browser. A DOI that fails often means a typo or an invented reference.
- **Questionable with a high score and a correction notice:** usually fine. Read the notice.
- **Questionable with a retraction notice:** replace the source or remove it, unless you are citing the retraction itself.
- **Verified – format fixes:** the source exists. Fix only the formatting items that apply.
- **Verified in All references, but you doubt it:** open the DOI. A good match with a verified record does not mean the source supports your claim.

## Reading the Summary tab

The Summary tab lists the total number of references and the count for each status. It also shows how many need format revision. The status counts add up to the total. The format-revision count does not fit that sum, because it includes references from every status, such as Questionable ones.

## Limits

- Matching can miss real works and occasionally accept the wrong one.
- RefCheck checks that a record exists. It does not check that a source is credible, peer reviewed or relevant to your argument.
- An automated check is not evidence of fabrication. Confirm every flagged reference yourself before you act on it.
