# HW1 Part 2: Business Context Exploration

Five strategic questions about Wildcat Capital's business, grounded in what `wildcat_loans_clean.csv` contains (2,340 loans; five loan purposes; four statuses; credit score, debt-to-income ratio and annual income). The questions ask Claude to reason about what these categories mean for the business, not to compute anything from the file.

The full text of every response is in [`claude_responses.md`](claude_responses.md).

| # | Requirement covered |
|---|---|
| Q1 | Credit risk metrics applied to Wildcat's credit score, DTI and income |
| Q2 | What a portfolio committee wants in a quarterly review, for Wildcat's loan-purpose mix |
| Q3 | Delinquency vs. default, mapped onto Wildcat's four statuses |
| Q4 | Segment risk for Education lending (extends Q2) |
| Q5 | Loan term and comparing defaults across origination years (extends Q1 and Q3) |

---

## Q1. Credit risk using Wildcat's borrower attributes

**Prompt sent:**
> Wildcat's loan file records each borrower's credit score, debt-to-income ratio and annual income, and about 2% of records have no credit score. In consumer lending, how are these three typically combined into a credit risk view? Which cut-offs or bands do lenders commonly use, and which of the three tends to predict default best?

**Summary of Claude's response:**
Claude described credit score as a measure of repayment track record, DTI as a measure of capacity, and income as context for both. It gave common bands: credit tiers of subprime (below 620), near-prime, prime and super-prime (720+), and DTI break points at 36%, 43% and 50%. It suggested a simple credit tier × DTI grid showing default rate and loan count in each cell. It said credit score is usually the strongest single predictor, with DTI adding information at the high end. It advised treating the missing-score loans as their own band rather than dropping or averaging them.

**Follow-up question this raised:**
If we build a credit tier × DTI grid for Wildcat, which cells have too few loans to trust, and what default rate does the no-score group actually have?

---

## Q2. What a portfolio committee wants in a quarterly review

**Prompt sent:**
> By count, our portfolio is about 31% Home Improvement, 26% Auto, 20% Personal, 14% Business and 9% Education. What would a portfolio committee typically want to see in a quarterly review for a lender with this mix, and which segments usually deserve their own section?

**Summary of Claude's response:**
Claude outlined a committee pack that moves from portfolio overview to credit quality trends (delinquency, default, charge-offs over four to eight quarters), then segments, risk distributions of new loans, concentrations, and an actions and watch list. It stressed showing the mix by both loan count and dollar balance, because Business loans are individually larger and so carry more weight in dollars than their 14% count suggests. It recommended separate sections for Business (concentration risk), Personal (unsecured, so higher losses) and Home Improvement (largest segment, drives the headline numbers). It said the pack should end with decisions, not just charts.

**Follow-up question this raised:**
What share of Wildcat's *dollar* balance is Business loans, compared with its 14% share of loan count?

---

## Q3. Delinquency vs. default and Wildcat's four statuses

**Prompt sent:**
> Wildcat uses four loan statuses: Current, Paid Off, Delinquent and Default. What is the industry difference between delinquency and default, including the usual days-past-due stages? How should we interpret our four labels? For example, is Delinquent a leading indicator of Default, and should Paid Off loans count in the denominator of a default rate?

**Summary of Claude's response:**
Claude explained that delinquency means a payment is late and is tracked in days-past-due buckets (30–59, 60–89, 90+), while default is a more serious, lender-defined failure, and that regulated banks generally charge off closed-end consumer loans at 120 days past due. It mapped Wildcat's labels to paying as agreed (Current), warning state (Delinquent), failed (Default) and closed successfully (Paid Off), and noted that a single Delinquent label hides how far behind each loan is. It called delinquency a leading indicator of default, measured with roll rates. On the denominator, it said to include Paid Off loans for a lifetime default rate but use only active loans for current risk, and always state which one is used.

**Follow-up question this raised:**
Can we get days-past-due data from the loan system, or only the single Delinquent label?

---

## Q4. Education lending as a distinct risk segment

**Prompt sent:**
> Education is our smallest segment, about 9% of loans. How does education lending differ in risk from Auto or Home Improvement, given that borrowers' current income may be low but expected to rise? Should debt-to-income be judged differently for that segment?

**Summary of Claude's response:**
Claude identified three differences: education loans have no collateral (so losses on default are higher), repayment depends on future income (so defaults tend to appear later in the loan's life), and outcomes depend on whether the borrower finishes the program and finds work. It argued that a strict DTI cut-off on current income can misjudge these borrowers, and that lenders often add factors like program completion or a co-signer. For Wildcat, it recommended reporting Education separately and comparing default rates by loan age. It also warned that with about 210 loans, the segment's rates will be noisy, so counts should be shown alongside percentages.

**Follow-up question this raised:**
Do Wildcat's Education loans default later in their life than other purposes?

---

## Q5. Loan term and comparing defaults across origination years

**Prompt sent:**
> Our loan terms run from 36 to 120 months. How does loan term interact with credit risk, and how should a committee compare default rates across loans originated in different years?

**Summary of Claude's response:**
Claude said longer terms generally carry more risk: more time for a borrower's situation to change, slower pay-down, and collateral that can lose value faster than the balance falls. It warned that raw default rates across origination years are misleading because older loans have had more time to default. The standard fix is a vintage curve: cumulative default rate by months since origination for each cohort, which lines up every cohort at the same age. It recommended splitting vintages by term bucket and treating the newest cohorts with caution.

**Follow-up question this raised:**
Does Wildcat's default rate rise with loan term when loans of the same age are compared?
