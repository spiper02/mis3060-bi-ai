# HW2 Part 2B: Review Session Transcript

A **new** Claude session, separate from the one that generated the script, given only the script and then the terminal output. The prompts are the ones the assignment specifies. Claude's replies are reproduced with formatting lightly condensed; no findings or recommendations were removed.

---

## Prompt 1: the code

> [complete contents of `hw02/hw02_eda.py`]
>
> Walk me through each section of this script, including the grouping, correlation, and charting steps. What should I see in the terminal when I run it? List each expected output value explicitly.

### Claude's reply

**One caveat first:** I can only see the script, not `fact_transactions.csv`. That means I can tell you exactly what each line of output will look like, but I can't give you the actual numbers (means, counts, correlations, dates). Any numbers I listed would be made up. The one value written into the script is the expected shape, `(298772, 9)`.

**Setup.** `matplotlib.use("Agg")` saves charts to files without opening any windows. All paths are built from the repo root, so the script works from any folder. `out()` prints a line and also adds it to `profile_lines`; `heading()` prints a numbered title between two lines of 70 `=` signs.

**Sections and terminal output.**
1. **Load:** prints `Loaded data/raw/fact_transactions.csv`. This uses plain `print`, so it is not saved to the profile file.
2. **Shape:** `Rows: N   Columns: M   Shape: (N, M)`; if the file is as expected, `Rows: 298,772   Columns: 9   Shape: (298772, 9)`.
3. **Columns and types:** one line per column with its pandas type (`int64`, `float64` or `object`). I can't see the order or the types from the code.
4. **Missing values:** a count for each column. Expect some for `security_id` (the script says blanks are ignored) and `shares` (the scatter step drops missing shares).
5. **Descriptive statistics:** count, mean, std, min, 25%, median, 75% and max for every numeric column. ID columns stored as integers will show up too, even though their statistics mean nothing.
6. **Transaction types:** each type with count and percentage, most common first, then `Unique transaction types: K`.
7. **Unique entities:** distinct counts for clients, advisors and securities; `nunique()` skips blanks.
8. **Date range:** the type of `txn_date` (probably `object`, since it is never converted), then the earliest and latest values. Because these are compared as text, the result is only correct if the dates look like `YYYY-MM-DD`.
9. **Duplicates:** `keep=False` counts every row whose `txn_id` repeats, not just the extra copies.
10. **Amount distribution:** mean, median and skewness with a label. With money amounts, expect the mean above the median and positive skew.

**Grouping.** Section 11 groups by `txn_type` and gives the count, mean and median of `amount`, sorted by mean. Section 13 gives the min and max of `shares` and the number of negatives per type; types with no shares print `no shares` and a count of 0, followed by `Total rows with negative shares: X`.

**Correlation.** A 3×3 Pearson table for `shares`, `price`, `amount`, rounded to 2 decimals, with 1.00 on the diagonal. Three columns give only three pairs, so the "three strongest" list is just all three pairs sorted by absolute value. Rows with missing values are skipped pair by pair.

**Shape check.** Prints either `Shape check passed: (298772, 9) matches the expected (298772, 9).` or a `WARNING:` line; plain `print`, so not saved to the profile.

**Charts.** None print anything. `hist_amount.png`: 100 bins, red dashed mean line, green solid median line (a log scale might help if heavily skewed). `box_amount_by_type.png`: horizontal boxes by type, ordered by median. `scatter_shares_amount.png`: shares vs. amount for rows with shares, one colour per type, `markerscale=6` in the legend.

**Save.** Ends with `Saved files:` and the four paths. The profile file contains sections 2–13 only.

---

## Prompt 2: the output

> [complete contents of `hw02/terminal_output.txt`]
>
> Here is the terminal output from running an EDA script on a wealth management transaction dataset. What does each value mean? Flag anything that looks unexpected or that I should investigate before using this data in an analysis.

### Claude's reply

**Short version:** the file loads cleanly, with the expected shape, no duplicate IDs and no gaps in the core fields. But four things need explaining before you analyze it: 836 Buy rows with negative shares, Dividend amounts as large as trades, very large outliers in Advisory Fee, and dates and IDs stored with the wrong types.

**What each section tells you.**
- **Shape:** 298,772 × 9, matching what the script expects.
- **Types:** `security_id` is a float only because it has missing values. `txn_date` and `txn_type` are text (`str` is pandas' newer text type).
- **Missing values:** `security_id`, `shares` and `price` each have 101,597 blanks, which equals Deposit (35,981) + Advisory Fee (35,766) + Withdrawal (29,850) exactly, and section 13 shows those types have no shares. These are **structural blanks** (cash movements have no security), not missing data. Don't fill them in.
- **Descriptive statistics:** ID rows are meaningless. Shares up to 500, price 10–500, amount $13.33–$249,302.33 (about 500 × 500).
- **Transaction types:** six; Buy most common (27.97%), Withdrawal least (9.99%).
- **Unique entities:** 2,700 clients, 25 advisors, 500 securities.
- **Date range:** 2020-01-01 to 2024-12-30, still text.
- **Duplicates:** none; `txn_id` is a unique key.
- **Amount distribution:** mean $54,075, median $41,220, skewness 1.15, a long right tail.
- **Amount by type:** Buy, Sell, Dividend about $64k; Deposit and Withdrawal about $50k; Advisory Fee $7,375 mean but $859 median.
- **Correlation:** shares–amount 0.65, price–amount 0.64 (consistent with amount ≈ shares × price); shares–price 0.00.

**Flags to investigate.**
1. **836 Buy rows have negative shares**, as low as −499.63, while every Sell has positive shares, so the sign doesn't mean direction. Yet `amount` is never negative. Find out whether they are reversals, corrections, cancelled trades or entry errors, then decide whether to drop, flip, or categorize them.
2. **Dividend amounts look wrong for dividends.** They average about $64k, like trades. Check whether `amount` is really shares × price and how dividends are recorded.
3. **Advisory Fee is heavily skewed** (mean about 8.6× the median). Look at the biggest fees before reporting an average fee.
4. **Amounts are always positive**, so net flows need a sign applied from `txn_type`.
5. **Some types need converting:** `txn_date` with `pd.to_datetime` (text sorting only works here because the dates are `YYYY-MM-DD`); IDs to nullable `Int64` or categories.
6. **Check the dates:** 2020-01-01 is a market holiday, so look at trades on weekends or holidays; the data ends 2024-12-30, not 12-31; check monthly counts for gaps.
7. **Client IDs have gaps:** the highest `client_id` is 3,192 but only 2,700 clients appear. This matters when joining to a client table.
8. **The data may be synthetic** (even quartiles, exactly 0.00 correlation, round type shares). Fine for homework, but don't present the patterns as real client behaviour.
9. **Not checked by the script:** amount vs. shares × price on trades, zero amounts, clients with more than one advisor, security IDs on cash rows.

Settle flags 1–3 before any grouping or modelling.

---

## Follow-up question

> For the 836 Buy rows with negative shares, how can I tell whether they are data-entry sign errors or legitimate reversal/correction entries? What specific checks would you run in pandas?

### Claude's reply

Start with `neg = df[(df.txn_type=="Buy") & (df.shares<0)]`.
1. **Look for a matching original.** A reversal should cancel an earlier Buy with the same client, security and opposite share count: `neg.assign(s=-neg.shares).merge(df[df.shares>0], left_on=["client_id","security_id","s"], right_on=["client_id","security_id","shares"])`. Most matching → reversals; few → suspect sign errors.
2. **Check whether amount ≈ |shares| × price.** If amount matches the size of the trade, someone probably only dropped the minus sign.
3. **Look for patterns** by `advisor_id`, `client_id` and month. Clustering suggests a system or entry error; an even spread suggests normal corrections.
4. **Compare share sizes** to normal Buys; the same 1–500 spread suggests a flipped sign.
5. **Check holdings:** a running signed-share total per client and security that drops below zero shows the negatives don't make sense as reversals.

If still unclear, ask the data owner, and flag these rows instead of dropping them.
