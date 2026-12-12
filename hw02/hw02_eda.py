# =============================================================================
# Script:   hw02_eda.py
# Dataset:  data/raw/fact_transactions.csv (Wildcat Capital client transactions)
# Author:   Solomon Piper
# Generated: by Claude from hw02/specification.md
# Purpose:  Profile the transaction file (shape, types, missing values,
#           distributions, groupings, correlations, anomalies) before any
#           analysis, and save a text profile plus three charts.
# Run from the repository root:  python hw02/hw02_eda.py
# =============================================================================

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # save charts to files without opening a window
import matplotlib.pyplot as plt
import matplotlib.ticker  # dollar formatting on chart axes
import pandas as pd
import seaborn as sns

# --- Paths: everything is located relative to the repository root -----------
REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = REPO_ROOT / "data" / "raw" / "fact_transactions.csv"
HW_DIR = REPO_ROOT / "hw02"
CHART_DIR = HW_DIR / "charts"
PROFILE_FILE = HW_DIR / "hw02_profile.txt"
EXPECTED_SHAPE = (298772, 9)

# Everything printed for steps 2-13 is also collected here for the profile file
profile_lines = []


def out(text=""):
    """Print a line to the terminal and keep a copy for the profile file."""
    print(text)
    profile_lines.append(str(text))


def heading(number, title):
    """Print a numbered section heading."""
    out()
    out("=" * 70)
    out(f"{number}. {title}")
    out("=" * 70)


# --- 1. Load the data --------------------------------------------------------
df = pd.read_csv(DATA_FILE)
print(f"Loaded {DATA_FILE.relative_to(REPO_ROOT)}")

# --- 2. Shape ----------------------------------------------------------------
heading(2, "SHAPE")
out(f"Rows: {df.shape[0]:,}   Columns: {df.shape[1]}   Shape: {df.shape}")

# --- 3. Column names and data types (as loaded, no conversion) ---------------
heading(3, "COLUMNS AND DATA TYPES")
for col, dtype in df.dtypes.items():
    out(f"{col:<15} {dtype}")

# --- 4. Missing values per column --------------------------------------------
heading(4, "MISSING VALUES PER COLUMN")
for col, n_missing in df.isna().sum().items():
    out(f"{col:<15} {n_missing:,}")

# --- 5. Descriptive statistics for numeric columns ---------------------------
heading(5, "DESCRIPTIVE STATISTICS (NUMERIC COLUMNS)")
stats = df.describe().T.rename(columns={"50%": "median"})
stats = stats[["count", "mean", "std", "min", "25%", "median", "75%", "max"]]
with pd.option_context("display.float_format", "{:,.2f}".format, "display.width", 120):
    out(stats.to_string())

# --- 6. Transaction type counts and percentages ------------------------------
heading(6, "TRANSACTION TYPES (MOST TO LEAST FREQUENT)")
type_counts = df["txn_type"].value_counts()
type_pct = df["txn_type"].value_counts(normalize=True) * 100
for txn_type in type_counts.index:
    out(f"{txn_type:<15} {type_counts[txn_type]:>8,}   {type_pct[txn_type]:6.2f}%")
out(f"Unique transaction types: {df['txn_type'].nunique()}")

# --- 7. Unique clients, advisors and securities ------------------------------
heading(7, "UNIQUE ENTITIES")
out(f"Clients:    {df['client_id'].nunique():,}")
out(f"Advisors:   {df['advisor_id'].nunique():,}")
out(f"Securities: {df['security_id'].nunique():,}  (blank security_id ignored)")

# --- 8. Date range (txn_date kept as loaded) ---------------------------------
heading(8, "DATE RANGE")
out(f"txn_date data type: {df['txn_date'].dtype}")
out(f"Earliest txn_date: {df['txn_date'].min()}")
out(f"Latest txn_date:   {df['txn_date'].max()}")

# --- 9. Duplicate txn_id check -----------------------------------------------
heading(9, "DUPLICATE txn_id CHECK")
dup_count = df["txn_id"].duplicated(keep=False).sum()
out(f"Rows whose txn_id appears more than once: {dup_count:,}")

# --- 10. Amount: mean, median, skewness --------------------------------------
heading(10, "AMOUNT DISTRIBUTION")
amount_mean = df["amount"].mean()
amount_median = df["amount"].median()
amount_skew = df["amount"].skew()
out(f"Mean amount:     ${amount_mean:,.2f}")
out(f"Median amount:   ${amount_median:,.2f}")
shape_word = "right-skewed" if amount_skew > 0 else "left-skewed" if amount_skew < 0 else "symmetric"
out(f"Skewness:        {amount_skew:.2f} ({shape_word})")

# --- 11. Amount by transaction type ------------------------------------------
heading(11, "AMOUNT BY TRANSACTION TYPE (SORTED BY MEAN, DESCENDING)")
by_type = (
    df.groupby("txn_type")["amount"]
    .agg(count="count", mean="mean", median="median")
    .round(2)
    .sort_values("mean", ascending=False)
)
with pd.option_context("display.float_format", "{:,.2f}".format):
    out(by_type.to_string())

# --- 12. Correlations among shares, price and amount -------------------------
heading(12, "CORRELATION MATRIX: shares, price, amount")
corr = df[["shares", "price", "amount"]].corr().round(2)
out(corr.to_string())
pairs = []
cols = list(corr.columns)
for i in range(len(cols)):
    for j in range(i + 1, len(cols)):  # each pair once, no self-pairs
        pairs.append((cols[i], cols[j], corr.iloc[i, j]))
pairs.sort(key=lambda p: abs(p[2]), reverse=True)
out()
out("Three strongest correlations (by absolute value):")
for rank, (a, b, r) in enumerate(pairs[:3], start=1):
    out(f"  {rank}. {a} - {b}: {r:.2f}")

# --- 13. Negative shares by transaction type ---------------------------------
heading(13, "SHARES BY TRANSACTION TYPE (MIN, MAX, NEGATIVE COUNT)")
shares_by_type = df.groupby("txn_type")["shares"].agg(
    min="min", max="max", negative_count=lambda s: int((s < 0).sum())
)
out(shares_by_type.to_string(na_rep="no shares"))
out(f"Total rows with negative shares: {int((df['shares'] < 0).sum()):,}")

# --- 14. Shape warning -------------------------------------------------------
print()
if df.shape != EXPECTED_SHAPE:
    print(f"WARNING: shape is {df.shape}, expected {EXPECTED_SHAPE}. Check the input file.")
else:
    print(f"Shape check passed: {df.shape} matches the expected {EXPECTED_SHAPE}.")

# --- 15. Charts --------------------------------------------------------------
CHART_DIR.mkdir(parents=True, exist_ok=True)

# Histogram of amount with mean and median lines
fig, ax = plt.subplots(figsize=(10, 6))
ax.hist(df["amount"], bins=100, color="#4C72B0", edgecolor="white", linewidth=0.3)
ax.axvline(amount_mean, color="#C44E52", linestyle="--", linewidth=2,
           label=f"Mean: ${amount_mean:,.0f}")
ax.axvline(amount_median, color="#55A868", linestyle="-", linewidth=2,
           label=f"Median: ${amount_median:,.0f}")
ax.set_title("Distribution of Transaction Amount (all transaction types)")
ax.set_xlabel("Amount ($)")
ax.set_ylabel("Number of transactions")
ax.xaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("${x:,.0f}"))
ax.legend()
fig.tight_layout()
fig.savefig(CHART_DIR / "hist_amount.png", dpi=120)
plt.close(fig)

# Horizontal box plot of amount by transaction type (ordered by median)
order = df.groupby("txn_type")["amount"].median().sort_values().index.tolist()
fig, ax = plt.subplots(figsize=(10, 6))
sns.boxplot(data=df, x="amount", y="txn_type", order=order, orient="h",
            color="#4C72B0", fliersize=1.5, ax=ax)
ax.set_title("Transaction Amount by Transaction Type")
ax.set_xlabel("Amount ($)")
ax.set_ylabel("Transaction type")
ax.xaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("${x:,.0f}"))
fig.tight_layout()
fig.savefig(CHART_DIR / "box_amount_by_type.png", dpi=120)
plt.close(fig)

# Scatter of shares vs amount, colored by transaction type
fig, ax = plt.subplots(figsize=(10, 6))
with_shares = df.dropna(subset=["shares"])
for t in sorted(with_shares["txn_type"].unique()):
    part = with_shares[with_shares["txn_type"] == t]
    ax.scatter(part["shares"], part["amount"], s=2, alpha=0.25, label=t)
ax.set_title("Shares vs. Amount by Transaction Type (rows with shares only)")
ax.set_xlabel("Shares")
ax.set_ylabel("Amount ($)")
ax.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("${x:,.0f}"))
ax.legend(markerscale=6, title="txn_type")
fig.tight_layout()
fig.savefig(CHART_DIR / "scatter_shares_amount.png", dpi=120)
plt.close(fig)

# --- 16. Save the profile (steps 2-13) ---------------------------------------
PROFILE_FILE.write_text("\n".join(profile_lines) + "\n", encoding="utf-8")

print()
print("Saved files:")
for path in [PROFILE_FILE, CHART_DIR / "hist_amount.png",
             CHART_DIR / "box_amount_by_type.png", CHART_DIR / "scatter_shares_amount.png"]:
    print(f"  {path.relative_to(REPO_ROOT)}")
