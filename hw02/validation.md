# HW2 Validation Record

This record covers all five Week 4 validation methods:

| Method | Section |
|---|---|
| 1. Known-answer benchmarks | 2A |
| 2. Ask Claude to explain the code | 2B (Prompt 1) |
| 3. Ask Claude to explain the output | 2B (Prompt 2) |
| 4. Business-reasonableness check | 2C (Questions 1–5) |
| 5. Cross-validation | 2C (Questions 6–8) |

## Run log (1C)

`python hw02/hw02_eda.py` ran without errors in a few seconds. It printed all 13 profile sections and the shape check, and saved `hw02_profile.txt` and the three charts. The full terminal output is in [`terminal_output.txt`](terminal_output.txt).

Fixes during development, both made through follow-up prompts to Claude:
- **Box plot warning.** The first version used matplotlib's `vert=False` option, which printed a deprecation warning on a test run. Claude switched the chart to `seaborn.boxplot(..., orient="h")`. The chart content is unchanged.
- **Implicit import.** `matplotlib.ticker` was used without being imported directly. Claude added the import; the output was identical afterward.

---

## 2A: Known-Answer Benchmarks

| Check | Expected | Your Script Produced | Match? | Notes |
|---|---|---|---|---|
| Dataset shape | (298772, 9) | (298772, 9) | Yes | Shape check line also passed |
| Null count — `security_id` | 101,597 | 101,597 | Yes | Same count in `shares` and `price` |
| Null count — `amount` | 0 | 0 | Yes | |
| Unique `txn_type` values | 6 | 6 | Yes | |
| Count of `Buy` transactions | 83,556 | 83,556 | Yes | Confirmed again by cross-validation |
| `txn_date` data type | object | `str` | Yes | pandas 3 prints text columns as `str`; older pandas prints `object`. Both mean text, not a date type |
| Earliest `txn_date` | 2020-01-01 | 2020-01-01 | Yes | |
| Latest `txn_date` | 2024-12-30 | 2024-12-30 | Yes | |
| Duplicate `txn_id` count | 0 | 0 | Yes | |
| Mean `amount` | $54,075.17 | $54,075.17 | Yes | |
| Median `amount` | $41,220.48 | $41,220.49 | Yes | The true median is 41,220.485 (midpoint of the two middle values); the script's dollar formatting rounds the half-cent up |
| Skewness of `amount` | 1.15 | 1.15 | Yes | Right-skewed |
| Correlation `shares`–`amount` | 0.65 | 0.65 | Yes | |
| Correlation `price`–`amount` | 0.64 | 0.64 | Yes | |
| Correlation `shares`–`price` | 0.00 | 0.00 | Yes | |
| Negative `shares` count (Buy only) | 836 | 836 (all Buy) | Yes | Minimum −499.63 |
| Profile file created | Yes | Yes | Yes | `hw02/hw02_profile.txt` |
| Chart files created (3) | Yes | Yes | Yes | `hist_amount.png`, `box_amount_by_type.png`, `scatter_shares_amount.png` |

All 18 rows match, so no mismatch investigation was needed. The grouping benchmark also matches to the cent for every type: Dividend 53,864 / $64,077.30 / $48,805.60; Buy 83,556 / $63,738.49 / $47,893.58; Sell 59,755 / $63,635.55 / $48,080.16; Deposit 35,981 / $50,588.07 / $50,760.33; Withdrawal 29,850 / $49,997.34 / $49,843.42; Advisory Fee 35,766 / $7,375.17 / $859.12.

---

## 2B: Explain the Code and Output

Both prompts went, in order, to a **new** Claude session that had not generated the script. Full transcript: [`review_session.md`](review_session.md).

**1. Did Claude's predicted outputs (Prompt 1) match what I saw?**
Claude wouldn't predict specific numbers, because it hadn't seen the data and said any values would be made up. It described each line's structure instead, with the expected shape as the only hard number. Every structural prediction matched: section order, headings, the "Shape check passed" line, `no shares` for the non-trade types, the three correlation pairs and the four saved-file lines. Discrepancies: it predicted `txn_date`/`txn_type` would show as `object`, but my terminal shows `str` (pandas 3; same meaning). Its warning that the date range is only correct for `YYYY-MM-DD` text didn't cause a problem, because every date in this file uses that format.

**2. What did Claude flag (Prompt 2)?**
- 836 Buy rows with negative shares
- Dividend amounts as large as trades (about $64k average), which isn't realistic for dividend payments
- Advisory Fee heavily skewed (mean about 8.6× the median)
- `txn_date` stored as text; amounts always positive, so net flows need a sign from `txn_type`
- 2020-01-01 is a market holiday, so check for weekend or holiday trades
- `client_id` reaches 3,192 with only 2,700 clients present, which matters for joins
- Signs the data may be synthetic

**3. Did Claude mention the 101,597 nulls in `security_id`? What explanation did it give?**
Yes. It added Deposit (35,981) + Advisory Fee (35,766) + Withdrawal (29,850) = 101,597 and called them structural blanks: cash movements have no security, shares or price, so they shouldn't be filled in. I confirmed with a crosstab: those three types are 100% blank and Buy, Sell and Dividend are 0% blank.

**4. Did Claude flag `txn_date`? Why does it matter for time series?**
Yes. It said to convert `txn_date` with `pd.to_datetime`, noting that text sorting only gave the right range because every value is `YYYY-MM-DD`. For time-series work, text dates can't be grouped by month or year, put in true time order with confidence, or subtracted to measure gaps between transactions. They have to be real dates first.

**5. Do the three charts match Claude's explanation?**
- **`hist_amount.png`:** Matches. There's a long right tail, and the red dashed mean line ($54,075) sits right of the green median line ($41,220), consistent with skewness of 1.15. One thing Claude didn't predict: a tall spike in the lowest bin, which is the many small Advisory Fees.
- **`box_amount_by_type.png`:** Matches Claude's fee flag. The Advisory Fee box is squeezed near $0 with a long run of outliers. Buy, Sell and Dividend have nearly identical boxes, which shows Claude's point that dividends look trade-sized. Deposit and Withdrawal are symmetric.
- **`scatter_shares_amount.png`:** Matches and makes the anomaly visible. Positive-share points form a fan rising from zero (amount tied to shares × price). A separate mirror-image cloud of Buy points sits on the negative side with positive amounts. Only Buy, Dividend and Sell appear, as Claude predicted. One difference: positive-side Buy points are mostly hidden under the Sell and Dividend points drawn on top.

**6. My follow-up question and Claude's answer:**
> *Q:* For the 836 Buy rows with negative shares, how can I tell whether they are data-entry sign errors or legitimate reversal/correction entries? What specific checks would you run in pandas?
>
> *A (summary; full text in `review_session.md`):* Look for a matching original Buy (same client, security, opposite share count); check whether amount ≈ |shares| × price; look for clustering by advisor, client or month; compare share sizes with normal Buys; and run a signed share total per client and security to see if positions go negative. If it's still unclear, ask the data owner and flag rather than drop.

I ran the first three checks. **0** of the 836 rows has a matching offsetting Buy. **All 836** have amount = |shares| × price exactly. They're spread across all 25 advisors and all five years. That's what sign errors look like, not reversals (see 2C, question 5).

---

## 2C: Business Check & Cross-Validation

### Business-reasonableness questions

**1. Which three types would have no security, and do the counts add up?**
Deposit, Withdrawal and Advisory Fee. They move cash in or out of an account or charge a fee; nothing is bought or sold. Dividends do have a security, because a specific holding pays them. The counts add up exactly: 35,981 + 29,850 + 35,766 = **101,597**, the null count in `security_id`, `shares` and `price`.

**2. What does it mean to have many more Buys (83,556) than Sells (59,755)?**
Clients are building positions over time rather than trading in and out. New money comes in (deposits of 35,981 vs. 29,850 withdrawals, plus dividends) and gets invested, and holdings are mostly kept. For a wealth manager that's a growing, long-term, buy-and-hold book, consistent with assets under management rising over the five years.

**3. What goes wrong computing average days between transactions with string dates?**
Python can't subtract one text value from another, so the calculation would fail with an error. Anything that gets around that by comparing text would put dates in alphabetical order, which only matches calendar order when every value uses the same `YYYY-MM-DD` format. A single row in another format would silently break the result. The column needs converting to a real date type first.

**4. Is about 108 clients per advisor plausible for an RIA?**
Yes. Industry guides put a typical advisor at about 50 to 150 clients and treat around 150 as the practical upper limit (SmartAsset, *How Many Clients Does a Financial Advisor Have?*, https://smartasset.com/advisor-resources/how-many-clients-does-a-financial-advisor-have). At about 108 each, Wildcat's advisors sit inside the normal range. That's busier than a high-net-worth boutique, but not overloaded.

**5. Two explanations for negative-share Buys, and what to do next:**
- **(a) Sign error during data entry or export:** the share count was recorded negative by mistake, but the trade was a normal purchase.
- **(b) A legitimate correction or reversal:** the row cancels an earlier Buy, for example a busted trade.

The evidence favors (a). A reversal should have a negative amount and an earlier Buy it offsets. Instead, all 836 rows have a **positive** amount equal to |shares| × price, **none** has a matching offsetting Buy, and they're spread across all 25 advisors and all five years, which looks like a systematic feed error rather than a few manual corrections. Next step: confirm with the trading system's owner against a sample of trade confirmations, then flip the sign during cleaning (HW4) and log every change.

### Cross-validation

Two separate prompts produced two scripts: [`crossval_a_direct.py`](crossval_a_direct.py) (Prompt A) and [`crossval_b_subtraction.py`](crossval_b_subtraction.py) (Prompt B).

**6. What did each script return?**
- Prompt A (direct filter, `txn_type == 'Buy'`): **83,556**
- Prompt B (298,772 total − 215,216 rows of the other five types): **83,556**

**7. Do the results agree?**
Yes. Both return 83,556, matching the benchmark, so every row carries one of the six expected labels exactly.

**8. Why verify a count with subtraction instead of direct filtering?**
The two methods fail in opposite ways. A direct filter only counts exact matches, so it silently misses variants like `" Buy "` or `"buy"`. Subtraction counts everything that isn't one of the other categories, so those same variants get added in. When the two agree, every row is accounted for and the labels are clean. When they disagree, there must be rows that don't fit the expected labels. Agreement between two independent methods is much stronger evidence than one number that looks right.
