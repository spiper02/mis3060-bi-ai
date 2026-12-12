# AI Usage Log

**Assignment:** HW3 - Data Ingestion (SEC 8-K Filings) **Student:** Solomon Piper

## Prompts sent to Claude

1. **Specification A (earnings pipeline):** sent as written in `specifications.md` → generated `hw03_earnings.py`.
2. **Specification B (executive events pipeline):** sent as written in `specifications.md`, in a new conversation → generated `hw03_executives.py`.
3. **Timeline prompt:** the Part 4 prompt from the assignment, sent word for word in a new conversation → generated `hw03_timeline.py`. It asks Claude to read both CSVs, calculate `days_to_nearest_earnings` and `event_timing` ("before earnings", "after earnings" or "same week" within 7 days), save `corporate_events_timeline.csv`, and print a per-company summary and a final before-vs-after count.

I also used the Part 5C prompt ("Write Python using yfinance to get the most recent quarterly revenue and net income for [ticker]") to generate `hw03_yfinance_check.py`.

## Reflection

I wrote both specifications first and had Claude generate the scripts, then ran them in VS Code and checked the output after each run. The earnings pipeline needed several rounds of follow-up fixes. **Walmart** didn't extract net income at all. **Walmart and NVIDIA** had quarters labeled from the outlook paragraph instead of the headline. **Microsoft and NVIDIA** each had one EPS value that was really a "$3.1 billion" figure or a $0.01 dividend. **JPMorgan's** older filing was missing because it files so many documents. The executive pipeline needed fixes for false names and names that got cut short, like "Kathryn Mc".

One thing the script did that I wouldn't have thought to specify: when the press release didn't state net income in a sentence, it fell back to reading the financial tables. That was correct and filled in Apple's, NVIDIA's and Walmart's net income, but those values come out in millions (like $29,789 million) while others are in billions, so the units in that column are mixed.

I checked Apple's revenue and EPS against Apple's own press release and against Yahoo Finance, and confirmed Doug Petno's appointment with JPMorgan's announcement.

Next time, I'd look at the raw press release text before writing the patterns, because most of my fixes came from wording I hadn't expected.
