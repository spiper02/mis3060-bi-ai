"""Prototype visuals: where did Wildcat Capital's 2024 AUM growth come from?

Reads ../../data/growth_extract.csv (grain: year x client_tier x region) and
writes three PNGs next to this script, one per Power BI visual option:

  option1_waterfall_bridge.png      - Waterfall chart (firm AUM bridge 2023 -> 2024)
  option2_100pct_stacked_bar.png    - 100% stacked bar chart (growth mix by tier / region)
  option3_scatter_rates.png         - Scatter chart (organic growth % vs market change %)

Balance rule (from the data README): ending_aum / ending_aum_ly are balances and
are summed across tiers/regions only WITHIN 2024, never across years.
net_flows / market_change are flows. market_change is a derived residual
(ending - prior ending - net flows), so it also contains fees and other cash effects.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
CSV = HERE / ".." / ".." / "data" / "growth_extract.csv"
YEAR = 2024

FLOW_C = "#1f6fb2"     # net flows (new money)
MKT_C = "#e08a1e"      # market change
BAL_C = "#8c8c8c"      # balances
TIER_C = {"Retail": "#2a9d8f", "HNW": "#6a4c93", "UHNW": "#c44536"}


def money(v, digits=1):
    a = abs(v)
    sign = "-" if v < 0 else ""
    if a >= 1e9:
        return f"{sign}${a / 1e9:.{digits + 1}f}B"
    if a >= 1e6:
        return f"{sign}${a / 1e6:.{digits}f}M"
    return f"{sign}${a / 1e3:.0f}K"


def style(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def load():
    df = pd.read_csv(CSV)
    y = df[df["year"] == YEAR].copy()
    if y.empty or y["ending_aum_ly"].isna().any():
        raise SystemExit(f"{YEAR} rows missing or prior-year balance blank")
    # Sanity: the derived identity must hold row by row.
    resid = (y["ending_aum"] - y["ending_aum_ly"] - y["net_flows"] - y["market_change"]).abs().max()
    assert resid < 1, f"AUM identity broken (max residual {resid})"
    return y


def option1_waterfall(y):
    start = y["ending_aum_ly"].sum()
    flows = y["net_flows"].sum()
    mkt = y["market_change"].sum()
    end = y["ending_aum"].sum()

    labels = [f"Dec {YEAR - 1}\nending AUM", "Net flows\n(new money)", "Market change\n(residual)", f"Dec {YEAR}\nending AUM"]
    bottoms = [0, start, start + flows, 0]
    heights = [start, flows, mkt, end]
    colors = [BAL_C, FLOW_C, MKT_C, BAL_C]

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.bar(labels, heights, bottom=bottoms, color=colors, width=0.6)
    for i, (b, h) in enumerate(zip(bottoms, heights)):
        txt = money(h) if i in (0, 3) else "+" + money(h)
        if i == 1:
            txt += f"\n({flows / (end - start):.1%} of growth)"
        if i == 2:
            txt += f"\n({mkt / (end - start):.1%} of growth)"
        ax.text(i, b + h + end * 0.01, txt, ha="center", va="bottom", fontsize=10, fontweight="bold")
    # connectors
    run = [start, start + flows, start + flows + mkt]
    for i, lvl in enumerate(run):
        ax.plot([i + 0.3, i + 0.7], [lvl, lvl], color="#555", lw=0.8, ls=":")
    ax.set_ylim(0, end * 1.15)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: money(v, 0)))
    ax.set_ylabel("Assets under management")
    ax.set_title(f"Option 1 - Waterfall: firm AUM bridge, Dec {YEAR - 1} to Dec {YEAR}\n"
                 f"AUM grew {money(end - start)} (+{(end - start) / start:.1%}); almost all of it was market change",
                 fontsize=12, loc="left")
    fig.text(0.01, 0.01, "Market change = ending AUM - prior ending AUM - net flows (includes performance, fees, other cash effects). "
             "Balances summed across tiers/regions within one year only.", fontsize=8, color="#555")
    style(ax)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(HERE / "option1_waterfall_bridge.png", dpi=150)
    plt.close(fig)


def option2_mix(y):
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.8), sharex=True)
    for ax, key, order in (
        (axes[0], "client_tier", ["Retail", "HNW", "UHNW"]),
        (axes[1], "region", None),
    ):
        g = y.groupby(key)[["net_flows", "market_change"]].sum()
        g["growth"] = g.sum(axis=1)
        g = g.loc[order] if order else g.sort_values("growth")
        if (g[["net_flows", "market_change"]] < 0).any().any():
            raise SystemExit("negative component: a 100% stacked bar would mislead")
        pf = g["net_flows"] / g["growth"] * 100
        pm = g["market_change"] / g["growth"] * 100
        ax.barh(g.index, pf, color=FLOW_C, label="Net flows (new money)")
        ax.barh(g.index, pm, left=pf, color=MKT_C, label="Market change")
        for i, (seg, row) in enumerate(g.iterrows()):
            ax.text(1, i, f"{pf.iloc[i]:.0f}%  {money(row.net_flows)}", va="center", ha="left",
                    fontsize=9, color="white" if pf.iloc[i] > 20 else "black", fontweight="bold")
            ax.text(99, i, f"{money(row.market_change)}  {pm.iloc[i]:.0f}%", va="center", ha="right",
                    fontsize=9, color="black", fontweight="bold")
            ax.text(101, i, f"growth {money(row.growth)}", va="center", ha="left", fontsize=9, color="#333")
        ax.set_xlim(0, 125)
        ax.set_xticks([0, 25, 50, 75, 100])
        ax.set_xticklabels([f"{t}%" for t in (0, 25, 50, 75, 100)])
        ax.set_title(f"By {'client tier' if key == 'client_tier' else 'advisor region'}", loc="left", fontsize=11)
        style(ax)
    axes[0].legend(loc="upper center", bbox_to_anchor=(1.05, -0.08), ncol=2, frameon=False)
    fig.suptitle(f"Option 2 - 100% stacked bar: share of each segment's {YEAR} AUM growth from new money vs markets\n"
                 "Retail is the only tier where new money is about half of growth; every region looks alike",
                 x=0.01, ha="left", fontsize=12)
    fig.tight_layout(rect=(0, 0.02, 1, 0.93))
    fig.subplots_adjust(wspace=0.25)
    fig.savefig(HERE / "option2_100pct_stacked_bar.png", dpi=150)
    plt.close(fig)


def option3_scatter(y):
    y = y.copy()
    y["organic"] = y["net_flows"] / y["ending_aum_ly"] * 100
    y["market"] = y["market_change"] / y["ending_aum_ly"] * 100
    fig, ax = plt.subplots(figsize=(10.5, 6.5))
    smax = y["ending_aum"].max()
    for tier, c in TIER_C.items():
        t = y[y["client_tier"] == tier]
        ax.scatter(t["organic"], t["market"], s=60 + 1400 * t["ending_aum"] / smax, color=c, alpha=0.65,
                   edgecolor="white", lw=1, label=tier)
        if tier == "Retail":  # spread out enough to label each region
            for _, r in t.iterrows():
                ax.annotate(f"{r.region}\n{money(r.net_flows)} flows", (r.organic, r.market), fontsize=8,
                            xytext=(8, -4), textcoords="offset points", color="#333")
        else:  # 5 regions overlap: label the cluster instead
            ax.annotate(f"{tier}: 5 regions, {money(t.net_flows.sum())} flows,\n"
                        f"organic {t.organic.min():.1f}-{t.organic.max():.1f}%",
                        (t.organic.max(), t.market.mean()), fontsize=8, color=c, fontweight="bold",
                        xytext=(30, 8 if tier == "UHNW" else -22), textcoords="offset points",
                        arrowprops=dict(arrowstyle="-", color=c, lw=0.8))
    firm_o = y["net_flows"].sum() / y["ending_aum_ly"].sum() * 100
    firm_m = y["market_change"].sum() / y["ending_aum_ly"].sum() * 100
    ax.axvline(firm_o, color="#999", ls="--", lw=0.8)
    ax.axhline(firm_m, color="#999", ls="--", lw=0.8)
    ax.text(firm_o + 0.1, ax.get_ylim()[0] + 0.3, f"firm organic growth {firm_o:.1f}%", fontsize=8, color="#555")
    ax.text(ax.get_xlim()[1], firm_m + 0.2, f"firm market change {firm_m:.1f}%", fontsize=8, color="#555", ha="right")
    ax.set_xlabel(f"Organic growth rate: {YEAR} net flows / Dec {YEAR - 1} AUM")
    ax.set_ylabel(f"Market change / Dec {YEAR - 1} AUM")
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    leg = ax.legend(title="Client tier (bubble = Dec 2024 AUM)", loc="center right", frameon=False)
    for h in leg.legend_handles:
        h.set_sizes([80])
    leg.get_title().set_fontsize(9)
    ax.set_title(f"Option 3 - Scatter: {YEAR} growth rates for each tier x region (15 points)\n"
                 "Retail clients bring new money (5-11% organic); HNW/UHNW grew almost only with markets",
                 loc="left", fontsize=12)
    style(ax)
    fig.tight_layout()
    fig.savefig(HERE / "option3_scatter_rates.png", dpi=150)
    plt.close(fig)


def main():
    y = load()
    option1_waterfall(y)
    option2_mix(y)
    option3_scatter(y)
    for p in sorted(HERE.glob("option*.png")):
        print("wrote", p.name)


if __name__ == "__main__":
    main()
