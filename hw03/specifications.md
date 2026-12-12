# HW3 Specifications

Two plain-English specifications, written before any code was generated. Each was sent to Claude as its own prompt.

Shared context for both: the five companies and their SEC CIK numbers are Apple (AAPL, 0000320193), Microsoft (MSFT, 0000789019), NVIDIA (NVDA, 0001045810), JPMorgan Chase (JPM, 0000019617) and Walmart (WMT, 0000104169). Use these exactly, without looking them up. Use only `requests`, `beautifulsoup4` and the Python standard library (plus `pandas` only if it makes saving the CSV simpler). Scripts are run from the repository root. I'm not a programmer, so put a plain-English comment above each section.

---

## Specification A — Earnings Pipeline (Item 2.02) → `hw03/hw03_earnings.py`

Write one Python script that builds a table of recent quarterly earnings figures from SEC 8-K filings.

1. **Identify myself to the SEC.** Every HTTP request the script makes, without exception, must send the header `User-Agent: MIS3060 Villanova spiper02@villanova.edu`. Put the header in one place and reuse it for every `requests.get()` call. Pause briefly (about 0.2 seconds) between requests so the script stays well under the SEC's limit of 10 requests per second.
2. **Find earnings filings.** For each of the five companies, download the EDGAR submissions file at `https://data.sec.gov/submissions/CIK{cik}.json` (the CIK as the 10-digit number above). In its list of recent filings, keep only filings whose form is `8-K` and whose `items` field contains `2.02` (Results of Operations and Financial Condition).
3. **Keep the latest four.** Sort those filings newest first and keep the four most recent per company, which is one per quarter.
4. **Get the press release.** For each filing, build the filing index page URL from the company's CIK (without leading zeros) and the accession number (without dashes). On that page, find the exhibit that is the earnings press release: the `.htm` document whose type is `EX-99.1`, or if there isn't one, the first `EX-99` `.htm` document. Download it and convert the HTML to plain text, collapsing extra whitespace. If no press release exhibit can be found or downloaded, print a warning naming the company and filing, and move on to the next filing. The script must never crash because of one bad filing.
5. **Extract four fields from the text:**
   - **Quarterly revenue**: the headline revenue figure for the quarter, such as "quarterly revenue of $102.5 billion", "Revenue was $77.7 billion", "revenue of $47.1 billion" or "Consolidated revenue of $179.5 billion". Keep the number and its unit (million or billion) together, for example `$102.5 billion`.
   - **Diluted EPS**: earnings per diluted share for the quarter, such as "diluted earnings per share of $1.85", "Diluted earnings per share was $3.72", "GAAP earnings per diluted share ... $1.30", "$5.07 per share" or "GAAP EPS of $0.77".
   - **Net income**: such as "Net income was $27.7 billion" or "net income of $14.4 billion".
   - **Reporting period**: the quarter being reported, such as "fourth quarter fiscal 2025", "fiscal 2026 first quarter", "third-quarter 2025" or "quarter ended September 30, 2025". Report it in a consistent readable form.

   Try several common phrasings for each field, in order, and use the first match. Use the GAAP (reported) figures where both GAAP and non-GAAP appear.
6. **Show progress.** As each filing is processed, print one line in this exact format: `[Ticker] | [Period] | Revenue: $X | EPS: $X | Net Income: $X`.
7. **Save the table.** Save all rows to `hw03/earnings_history.csv` with these columns in this order: `company`, `ticker`, `cik`, `filing_date`, `period`, `revenue_reported`, `eps_diluted`, `net_income`. Then print a confirmation with the number of rows saved.
8. **Missing values.** When a field can't be extracted (no pattern matches), store the text `NOT_FOUND` in that cell. Never leave it blank or store `None`, because blank and "couldn't find it" mean different things.

---

## Specification B — Executive Events Pipeline (Item 5.02) → `hw03/hw03_executives.py`

Write one Python script that builds a table of executive and director changes from SEC 8-K filings.

1. **Identify myself to the SEC.** Use the same `User-Agent: MIS3060 Villanova spiper02@villanova.edu` header on every request, defined once and reused, with the same short pause between requests.
2. **Find the filings.** For each company, download the same submissions file and keep 8-K filings whose `items` contain `5.02` (Departure of Directors or Certain Officers; Election of Directors; Appointment of Certain Officers) **and** whose `filingDate` falls within the 12 months before the day the script is run.
3. **Read each filing.** Download the filing's main 8-K document (the `primaryDocument` in the submissions file) and convert it to plain text. Find the Item 5.02 section: the text from "Item 5.02" to the next "Item" heading or the signature block. From that section, extract for each event:
   - **event type**: `departure` (resigns, retires, steps down, leaves, will not stand for re-election, terminated), `appointment` (appointed, elected, named, promoted, will join), or `both` if the same sentence describes one person both leaving one role and taking another;
   - the person's **full name**;
   - their **title** (the role they are leaving or taking, e.g. "Chief Financial Officer" or "member of the Board of Directors");
   - the **effective date** of the change (e.g. "effective March 1, 2026"). If no date is stated, use `NOT_FOUND`.

   Use `NOT_FOUND` for any field that can't be extracted.
4. **One row per event.** If a filing describes more than one event (for example, one person departing and another being appointed), create a separate row for each. Don't create duplicate rows for the same person and event type within one filing.
5. **Show progress.** Print each event as it is extracted: `[Ticker] | [Date] | [Event Type] | [Name] | [Title]`, where Date is the filing date. If a 5.02 filing contains no departure or appointment (for example, it only covers compensation), print a short note saying so instead of creating a row.
6. **Companies with no events.** If a company has no Item 5.02 filings in the past 12 months, print `[Ticker]: No executive events in past 12 months` and continue. This is valid data, not an error, and the script must not crash.
7. **Save the table.** Save all events to `hw03/executive_events.csv` with columns `company`, `ticker`, `cik`, `filing_date`, `event_type`, `person_name`, `title`, `effective_date`. Save the file with these headers even if there are no events at all. Print a confirmation with the number of events saved.

---

## Revision after the first run

After the first run, I added one setting to both scripts: an **as-of date** (`AS_OF_DATE = "2026-09-30"`). The earnings pipeline uses the four most recent Item 2.02 filings made on or before that date. The executive pipeline's "past 12 months" covers the 12 months ending on that date instead of the day the script is run. This keeps the data window fixed at the assignment's intended period, so the results don't change depending on when the scripts are run.
