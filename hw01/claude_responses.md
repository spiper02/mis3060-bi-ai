# HW1 Appendix: Full Claude Responses

Full text of each Claude response used in `business_context.md` and `prompt_comparison.md`. The other deliverables only summarize or excerpt these, as the assignment asks. This file is the record they can be checked against.

---

## Part 2: Business Context Questions

### Q1. Credit risk attributes

**Prompt:** Wildcat's loan file records each borrower's credit score, debt-to-income ratio and annual income, and about 2% of records have no credit score. In consumer lending, how are these three typically combined into a credit risk view? Which cut-offs or bands do lenders commonly use, and which of the three tends to predict default best?

**Response:**

Lenders rarely look at these three in isolation. The usual approach is to treat credit score as the primary measure of *willingness and track record* to repay, debt-to-income (DTI) as the measure of *capacity* to repay, and income as context for both — a $40,000 earner and a $400,000 earner with the same DTI have very different cushions in dollar terms.

**Common bands.** Credit scores (FICO range 300–850) are usually grouped into tiers such as subprime (below 620), near-prime (620–659), prime (660–719) and super-prime (720+); exact cut-offs vary by lender and by bureau model. DTI is often banded at 36% (comfortable), 43% (a widely cited ceiling, historically tied to the Qualified Mortgage rule for home loans) and 50% (high risk for most unsecured lending). Income is typically banded into quantiles rather than fixed thresholds, because what counts as "high" depends on the region and product.

**Combining them.** A simple, explainable risk view is a grid: credit tier on one axis, DTI band on the other, with default rate (and loan count) in each cell. That grid shows whether, for example, a 700 score with 48% DTI behaves more like prime or near-prime. More formal approaches use a scorecard or logistic regression that weights all three.

**Which predicts best.** In most consumer portfolios, credit score is the single strongest predictor of default, because it already summarizes past repayment behavior. DTI adds meaningful information on top of it, especially at the high end. Income on its own is usually the weakest predictor once DTI is included.

**Missing scores.** Don't drop the roughly 2% of loans with no score or impute an average. Treat "no score" as its own band and track its default rate separately — thin-file borrowers often behave differently from scored borrowers, and the missing values may also indicate a data-capture problem worth raising.

---

### Q2. Quarterly portfolio committee review

**Prompt:** By count, our portfolio is about 31% Home Improvement, 26% Auto, 20% Personal, 14% Business and 9% Education. What would a portfolio committee typically want to see in a quarterly review for a lender with this mix, and which segments usually deserve their own section?

**Response:**

A quarterly committee pack usually moves from the whole portfolio to the segments that carry the most risk.

**1. Portfolio overview.** Outstanding balance and loan count, quarter-over-quarter change, new originations, and the mix by purpose — shown both by *count* and by *dollar balance*. With your mix, the two views will differ a lot: Business loans are 14% of loans but are likely a much larger share of dollars because they are individually bigger.

**2. Credit quality.** Delinquency rate, default rate and charge-offs, each with a trend line over at least four to eight quarters. Committees care more about direction than about a single number.

**3. Segment sections.** Business lending usually deserves its own section: larger exposures, more varied borrowers, and higher concentration risk (a handful of defaults can move the whole portfolio's loss rate). Personal loans also merit separate attention because they are typically unsecured, so losses on default are higher than for Auto (secured by the vehicle). Home Improvement, as your largest segment by count, drives the headline numbers and should be shown with its own trend.

**4. Risk distribution.** Credit score and DTI distributions of new loans versus the existing book, so the committee can see whether underwriting is loosening.

**5. Concentrations.** Exposure by state and by largest borrowers.

**6. Actions and watch list.** What changed, what management is doing about it, and which segments are on watch next quarter. A good pack ends with decisions, not just charts.

---

### Q3. Delinquency versus default

**Prompt:** Wildcat uses four loan statuses: Current, Paid Off, Delinquent and Default. What is the industry difference between delinquency and default, including the usual days-past-due stages? How should we interpret our four labels? For example, is Delinquent a leading indicator of Default, and should Paid Off loans count in the denominator of a default rate?

**Response:**

**Delinquency** means a payment is late. It is measured in days past due (DPD) and usually reported in buckets: 30–59, 60–89 and 90+ days. A delinquent loan can still "cure" if the borrower catches up. **Default** is a more serious, lender-defined state in which the loan is no longer expected to be repaid as agreed — often triggered at around 90 days past due, or by events such as bankruptcy. For regulated banks, closed-end consumer loans are generally charged off at 120 days past due under the federal Uniform Retail Credit Classification policy, and open-end credit (like credit cards) at 180 days.

**Your four labels.** *Current* = paying as agreed. *Delinquent* = behind but not yet written off — a warning state. *Default* = the loan has failed. *Paid Off* = closed successfully. Because your file has only one Delinquent label, you can't see how far behind each loan is; asking for DPD buckets would make the data much more useful.

**Is Delinquent a leading indicator?** Yes — in most portfolios, a meaningful share of delinquent loans roll into default, so a rising delinquency rate today usually predicts higher defaults in the following quarters. Roll rates (the share of loans that move from one bucket to the next each month) are the standard way to measure this.

**Denominator.** It depends on the question. For "what share of all loans we made have failed," include Paid Off loans (a cumulative or lifetime default rate). For "how risky is the book right now," use only active loans (Current + Delinquent) as the base. Always state which one you are using, because the numbers can differ substantially.

---

### Q4. Education lending

**Prompt:** Education is our smallest segment, about 9% of loans. How does education lending differ in risk from Auto or Home Improvement, given that borrowers' current income may be low but expected to rise? Should debt-to-income be judged differently for that segment?

**Response:**

Education loans differ from Auto and Home Improvement loans in three main ways.

**No collateral.** An Auto loan is secured by the car and a Home Improvement loan is often tied to a home; an education loan is secured by nothing. If it defaults, recovery is low, so loss given default is higher.

**Repayment depends on future income.** Borrowers are often early in their careers, so current income understates their ability to repay later, and some loans have deferment or grace periods where little is paid at first. That makes early performance look better than it will eventually be — defaults tend to show up later in the loan's life.

**Outcome uncertainty.** Repayment depends on whether the borrower completes the program and finds work in the field, which varies by program and school.

**Judging DTI.** A strict DTI cut-off based on current income can reject borrowers who will be fine and can't capture the risk that matters most (not finishing the program). Lenders in this space often supplement DTI with factors such as program completion, field of study, or a co-signer. For Wildcat, a practical step is to report Education DTI and default rates separately from the rest of the book rather than applying the portfolio-wide threshold, and to compare default rates by loan age so late-emerging defaults aren't missed.

Because the segment is small (about 210 loans), its rates will be noisy quarter to quarter — show counts alongside percentages.

---

### Q5. Loan term and vintage analysis

**Prompt:** Our loan terms run from 36 to 120 months. How does loan term interact with credit risk, and how should a committee compare default rates across loans originated in different years?

**Response:**

**Term and risk.** Longer terms generally mean more risk: there is more time for a borrower's situation to change, the balance is paid down more slowly, and for secured loans the collateral can lose value faster than the balance falls (common with long auto loans). Longer terms also often go to borrowers who need a lower monthly payment to qualify, which can itself be a sign of tighter affordability. Expect higher cumulative default rates on 84- to 120-month loans than on 36-month loans, all else equal.

**Comparing years: vintage analysis.** Comparing raw default rates across origination years is misleading because older loans have had more time to default. A loan made five years ago has had five years to fail; one made last year has had one. The standard fix is a vintage curve: for each origination year (cohort), plot the cumulative default rate against months since origination. That lines up every cohort at the same age so you can see whether, say, loans made in a given year are defaulting faster at 12 or 24 months than earlier cohorts did at the same point.

**Practical advice.** Report vintages separately by term bucket (short, medium, long), because a cohort with more long-term loans will look different for that reason alone. Be careful with the newest vintages — their curves are short and will look deceptively clean.

---

## Part 3: Prompt Engineering Comparison

### Strategy 1. Zero-shot

**Prompt:** What are the most important metrics for measuring credit risk in a consumer loan portfolio?

**Response:**

The most important credit risk metrics for a consumer loan portfolio fall into a few groups.

**Delinquency metrics.** The delinquency rate is the share of loans (or balances) that are past due, usually broken into 30, 60 and 90+ days past due. It is the earliest warning sign of trouble.

**Default and loss metrics.** The default rate measures the share of loans that have failed. The net charge-off rate is the balance written off, minus recoveries, as a share of average outstanding loans, usually annualized. These measure realized losses.

**Expected loss components.** Probability of default (PD), loss given default (LGD) and exposure at default (EAD). Expected loss = PD × LGD × EAD. These are used for pricing, reserving and capital planning.

**Borrower quality.** Average credit score and the distribution of scores, debt-to-income ratios, and the share of loans to subprime borrowers.

**Portfolio composition.** Concentration by product, geography and borrower segment, and loan-to-value ratios for secured loans.

**Trend and cohort metrics.** Roll rates (the share of loans moving from one delinquency bucket to the next) and vintage analysis (default curves by origination period).

Together, these show how risky the portfolio is today, how that risk is changing, and how much it may cost.

---

### Strategy 2. Role-assigned (role and audience)

**Prompt:** You are a senior credit risk analyst at Wildcat Capital, a regional consumer lender with about 2,340 loans across Auto, Personal, Home Improvement, Education and Business purposes. You are presenting to a portfolio committee of three senior executives who are not statisticians and have ten minutes for this item. What are the most important metrics for measuring credit risk in a consumer loan portfolio? For each metric, say what it tells the committee and what level or trend would worry you.

**Response:**

Good morning. I'll keep this to the five numbers I'd want you to watch every quarter.

**1. Delinquency rate.** The share of our loans that are behind on payments. This is our early-warning light: delinquent loans today are the defaults of the next two or three quarters. I'd be concerned if it rises two quarters in a row, even by a point, and especially if the rise is concentrated in one loan purpose.

**2. Default rate.** The share of loans that have failed. It tells you how much of the risk we took actually turned into losses. Watch the trend and the mix: a rising default rate in Business loans matters more than in Auto, because Business loans are larger and unsecured losses are harder to recover.

**3. Net charge-off rate.** The dollars we've written off, after recoveries, as a share of the book. This is the number that hits earnings. If it outpaces the interest margin we price into new loans, we are losing money on the risk we take.

**4. Credit quality of new loans.** The average credit score and debt-to-income ratio of loans we made this quarter, compared with the existing book. If new borrowers have lower scores or higher DTIs, our underwriting is loosening, and the losses will show up a year or more from now.

**5. Concentration.** How much of our exposure sits in one segment, state or a few large borrowers. A handful of large Business defaults could move our total loss rate on their own.

My recommendation: one page with these five, each shown as a trend with a target band, and a short note on anything outside its band.

---

### Strategy 3. Few-shot (output format example)

**Prompt:**

Answer using exactly the format in this example. The example is on a different topic; it only shows the structure I want.

Example:
**Metric:** Customer churn rate
**Definition:** Customers lost during a period ÷ customers at the start of the period
**Why it matters:** Shows whether the business is keeping the customers it acquires
**Warning sign:** Monthly churn above 5% for a subscription business, or rising for three months
**Data needed:** customer_id, start_date, end_date

Now answer this question in the same format, with five metrics: What are the most important metrics for measuring credit risk in a consumer loan portfolio?

**Response:**

**Metric:** Delinquency rate
**Definition:** Loans (or balances) 30+ days past due ÷ total active loans (or balances)
**Why it matters:** Earliest signal that borrowers are struggling; today's delinquencies become future defaults
**Warning sign:** Rising for two or more consecutive quarters, or a jump concentrated in one segment
**Data needed:** loan_id, loan_status or days_past_due, loan_amount, reporting_date

**Metric:** Default rate
**Definition:** Loans that have defaulted ÷ total loans in the cohort or portfolio
**Why it matters:** Measures how much of the credit risk taken actually materialized
**Warning sign:** Above the rate assumed in loan pricing, or rising faster than delinquency
**Data needed:** loan_id, loan_status, origination_date

**Metric:** Net charge-off rate
**Definition:** (Balances charged off − recoveries) ÷ average outstanding balances, annualized
**Why it matters:** The loss that reaches the income statement
**Warning sign:** Exceeds the credit-loss margin built into interest rates
**Data needed:** loan_id, charge_off_amount, recovery_amount, outstanding_balance

**Metric:** Average credit score of new originations
**Definition:** Mean credit score of loans originated in the period
**Why it matters:** Shows whether underwriting standards are holding, loosening or tightening
**Warning sign:** A drop of 10+ points versus the existing book, or a rising subprime (below 620) share
**Data needed:** loan_id, credit_score, origination_date

**Metric:** Debt-to-income (DTI) distribution
**Definition:** Share of loans in DTI bands (e.g., ≤36%, 36–43%, 43–50%, >50%)
**Why it matters:** Measures borrowers' capacity to keep paying if conditions worsen
**Warning sign:** Growing share of new loans above 43–50% DTI
**Data needed:** loan_id, debt_to_income_ratio, origination_date
