# RefCheck

RefCheck reads the reference list in a paper and checks each reference against free scholarly databases. For every reference it reports whether the work could be found, whether it has been retracted, and whether the formatting looks like APA 7. Results go into an Excel file saved next to your paper.

## RefCheck is a screening tool. It helps you spot references that need a closer look. It does not replace reading and verifying your sources.

## What you need

- A Windows or Mac computer. Windows needs the .exe file. Macs with Apple silicon need the Mac .zip file.
- An internet connection.
- A paper saved as .docx, .txt or .csv.
- Your own email address (see "Why RefCheck asks for your email").

You do not need to install Python.

## Download

Download the latest version from the Releases page of this project (to the right).

- Windows: RefCheck.exe
- Mac: RefCheck-macos.zip (double-click to unzip, which gives you RefCheck.app)

## Run it

1. Open RefCheck.
   - Windows: a "Windows protected your PC" message may appear because the app is not code-signed. Select "More info", then "Run anyway".
   - Mac: Control-click (or right-click) RefCheck.app, choose Open, then choose Open again. You only need to do this the first time.
2. Select Browse and choose your paper.
3. Type your own email address.
4. Optional: paste in a free Semantic Scholar API key. This makes checking faster (see below).
5. Select Check references and wait. A progress bar shows how far along it is. A paper with 50 references can take several minutes.
6. When the "Finished" message appears, open the Excel file saved next to your paper. It is named after your paper, with "_reference_check" added.

## How to prepare your paper

- Word files (.docx): the reference list must sit under a heading named "References" or "Reference List". The check stops at an "Appendix" heading if there is one.
- Text files (.txt): put one reference per line, or separate references with a blank line.
- CSV files: put one reference per row in the first column.

## Reading the report

The Excel file has these tabs:

- All references: every reference with its result.
- Not found: references that none of the databases could match. Check these first. Some are real but not indexed, such as older books, reports and websites. Some may be mistyped or invented.
- Questionable: partial matches, such as a similar title with a different year or author.
- Format revision: possible APA 7 formatting problems.
- Summary: totals and notes about how to use the results.

The APA checks are rough guidelines. For example, RefCheck cannot see italics in a plain-text file. Always confirm flagged items by hand.

See the file [Interpreting Results](Interpreting_results.md) for more information about the Excel file.

## Why RefCheck asks for your email

RefCheck looks up each reference in free, public services that libraries and researchers share. Each service gets a very large number of requests.

Your email address does three things:

1. **It tells the service who is using it.** If a program sends far too many requests or has a bug, the service can contact you instead of blocking everyone. Crossref, one of the databases RefCheck uses, asks automated tools to include a contact email for this reason.
2. **It earns better service from Crossref.** Crossref gives requests that include a contact email (its "polite" pool) higher rate limits and more simultaneous requests than anonymous ones. Without an email, RefCheck would be slower and more likely to be refused.
3. **It keeps your use separate from other people's.** Services may count requests per email address. If many colleagues all typed the same email, they could use up one shared allowance, and checks would start failing for everyone. Use your own address.

Please use your real, working address. Crossref does not verify addresses, but it may block an address if it tries to contact it and the message bounces.

Your email is sent only to the scholarly services listed below as part of each lookup. RefCheck does not store it or send it anywhere else. Your paper's text is not uploaded as a file. Each reference is sent to the databases as a search query, so do not check unpublished or confidential reference lists if that is a concern.

## Optional keys

- Semantic Scholar key (free): without one, RefCheck waits about 3 seconds between Semantic Scholar lookups. With a key, it waits about 1 second. You can request a key on the Semantic Scholar website.
- OpenAlex key (free): OpenAlex now uses API keys, and an email address alone no longer raises its limits. If checks fail with "too many requests" messages, request a free key from OpenAlex.

## Services used

Crossref, OpenAlex, Semantic Scholar and Open Library (for books).

## Troubleshooting

- "No References heading found": add a heading named References above your list, then run again.
- A lot of "Not found" results: check that your internet connection works. Then run the check again later, because the services sometimes slow down.
- The app will not open on a Mac: use Control-click, then Open, as described above.
- A message about saving the report: close the old Excel report if it is open, then run RefCheck again.

## License

The code is released under the MIT License (see the LICENSE file). This guide is released under CC BY 4.0.
