# HW1 Part 3: Prompt Engineering Comparison

**Question chosen:** *"What are the most important metrics for measuring credit risk in a consumer loan portfolio?"*

Each strategy was run as a separate prompt, with the zero-shot version first so it served as a genuine baseline. Full responses are in [`claude_responses.md`](claude_responses.md). Excerpts below are the first 150 words of each response.

---

## Strategy 1: Zero-shot

**Complete prompt:**
> What are the most important metrics for measuring credit risk in a consumer loan portfolio?

**First 150 words of Claude's response:**
> The most important credit risk metrics for a consumer loan portfolio fall into a few groups.
>
> **Delinquency metrics.** The delinquency rate is the share of loans (or balances) that are past due, usually broken into 30, 60 and 90+ days past due. It is the earliest warning sign of trouble.
>
> **Default and loss metrics.** The default rate measures the share of loans that have failed. The net charge-off rate is the balance written off, minus recoveries, as a share of average outstanding loans, usually annualized. These measure realized losses.
>
> **Expected loss components.** Probability of default (PD), loss given default (LGD) and exposure at default (EAD). Expected loss = PD × LGD × EAD. These are used for pricing, reserving and capital planning.
>
> **Borrower quality.** Average credit score and the distribution of scores, debt-to-income ratios, and the share of loans to subprime borrowers.
>
> **Portfolio composition.** Concentration by product, geography and borrower …

**Evaluation:**
- **Did well:** Accurate and well organized. It covered the standard set of credit risk metrics (delinquency buckets, default rate, net charge-offs, PD/LGD/EAD and expected loss) and grouped them logically.
- **Missing or generic:** It reads like a textbook list. Nothing is ranked by importance, nothing is tied to Wildcat or to an audience, and there are no warning levels. Several metrics (LGD, EAD, loan-to-value) need data that Wildcat's loan file doesn't contain, and the response doesn't flag that.

---

## Strategy 2: Role-assigned (role + audience)

**Complete prompt:**
> You are a senior credit risk analyst at Wildcat Capital, a regional consumer lender with about 2,340 loans across Auto, Personal, Home Improvement, Education and Business purposes. You are presenting to a portfolio committee of three senior executives who are not statisticians and have ten minutes for this item. What are the most important metrics for measuring credit risk in a consumer loan portfolio? For each metric, say what it tells the committee and what level or trend would worry you.

**First 150 words of Claude's response:**
> Good morning. I'll keep this to the five numbers I'd want you to watch every quarter.
>
> **1. Delinquency rate.** The share of our loans that are behind on payments. This is our early-warning light: delinquent loans today are the defaults of the next two or three quarters. I'd be concerned if it rises two quarters in a row, even by a point, and especially if the rise is concentrated in one loan purpose.
>
> **2. Default rate.** The share of loans that have failed. It tells you how much of the risk we took actually turned into losses. Watch the trend and the mix: a rising default rate in Business loans matters more than in Auto, because Business loans are larger and unsecured losses are harder to recover.
>
> **3. Net charge-off rate.** The dollars we've written off, after recoveries, as a share of the book. This is the number that hits …

**Evaluation:**
- **Did well:** It prioritized five metrics, explained each in plain language, said what trend would be a concern, and connected the risk to Wildcat's Business segment. It ended with a concrete recommendation (one page, trends with target bands). It's close to ready to present.
- **Missing or generic:** There are no formulas or precise definitions, so an analyst couldn't build the metrics from this alone. The warning levels are vague ("rises… even by a point"). It also didn't note that Wildcat's current file has no charge-off or recovery amounts, so metric 3 can't be calculated yet.

---

## Strategy 3: Few-shot (output format example)

**Complete prompt:**
> Answer using exactly the format in this example. The example is on a different topic; it only shows the structure I want.
>
> Example:
> **Metric:** Customer churn rate
> **Definition:** Customers lost during a period ÷ customers at the start of the period
> **Why it matters:** Shows whether the business is keeping the customers it acquires
> **Warning sign:** Monthly churn above 5% for a subscription business, or rising for three months
> **Data needed:** customer_id, start_date, end_date
>
> Now answer this question in the same format, with five metrics: What are the most important metrics for measuring credit risk in a consumer loan portfolio?

**First 150 words of Claude's response:**
> **Metric:** Delinquency rate
> **Definition:** Loans (or balances) 30+ days past due ÷ total active loans (or balances)
> **Why it matters:** Earliest signal that borrowers are struggling; today's delinquencies become future defaults
> **Warning sign:** Rising for two or more consecutive quarters, or a jump concentrated in one segment
> **Data needed:** loan_id, loan_status or days_past_due, loan_amount, reporting_date
>
> **Metric:** Default rate
> **Definition:** Loans that have defaulted ÷ total loans in the cohort or portfolio
> **Why it matters:** Measures how much of the credit risk taken actually materialized
> **Warning sign:** Above the rate assumed in loan pricing, or rising faster than delinquency
> **Data needed:** loan_id, loan_status, origination_date
>
> **Metric:** Net charge-off rate
> **Definition:** (Balances charged off − recoveries) ÷ average outstanding balances, annualized
> **Why it matters:** The loss that reaches the income statement
> **Warning sign:** Exceeds the credit-loss margin built into interest rates
> **Data needed:** loan_id, charge_off_amount, recovery_amount, outstanding_balance
>
> **Metric:** Average credit score of new …

**Evaluation:**
- **Did well:** The most consistent and the most buildable. Every metric has a definition with a formula, a warning threshold and a "data needed" line. Those lines map directly to columns, so this output works as a checklist for what a dashboard needs.
- **Missing or generic:** The format removed the prioritization and the business story; all five metrics look equally important. It assumes fields Wildcat doesn't have (charge-off and recovery amounts, days past due), and some thresholds (such as a "10+ point" drop in average score) are stated without a source.

---

## Conclusion

The few-shot prompt produced the most useful output for a BI analyst. Its fixed format forced a definition, a threshold and a "data needed" line for every metric, and that turns directly into a build checklist and a list of data gaps. The role-assigned prompt was the best for communication: it ranked the metrics and explained them in terms executives care about, but it was too loose to build from. The zero-shot prompt was accurate but generic, which makes it a good baseline and not much more. The best prompt would combine all three: a role and audience to get prioritization, plus a required format to get definitions and data requirements.

---

## Fact-Check

**1. The claim (from the Part 2, Q3 response):**
> "For regulated banks, closed-end consumer loans are generally charged off at 120 days past due under the federal Uniform Retail Credit Classification policy, and open-end credit (like credit cards) at 180 days."

**2. Source:**
Board of Governors of the Federal Reserve System, *Uniform Retail Credit Classification and Account Management Policy*.
https://www.federalreserve.gov/frrs/guidance/uniform-retail-credit-classification-and-account-management-policy.htm

**3. What the source says:**
The policy says closed-end retail loans that reach 120 cumulative days past due should be classified as loss and charged off, and open-end retail loans should be charged off at 180 days past due. It also says loans 90 days past due should be classified substandard, which fits Claude's separate point that default is often triggered around 90 days.

**4. Do they agree?**
Yes. Claude's claim matches the Federal Reserve source on both numbers (120 days for closed-end, 180 days for open-end), and it correctly described them as general rules for regulated banks. This kind of claim (a widely published regulatory standard) is one Claude tends to get right, because it appears consistently in many public sources. It still needs a citation before it goes in a report. Claude is much less reliable on portfolio-specific numbers, such as Wildcat's own default rates, which have no outside source and must be checked against the data itself.
