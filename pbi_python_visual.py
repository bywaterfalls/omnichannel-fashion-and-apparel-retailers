"""
Power BI Python Visual Script: 80/20 Margin Compression & Return Bleed Pareto
--------------------------------------------------------------------------------
INSTRUCTIONS IN POWER BI DESKTOP:
Drag the EXACT columns below (lowercase snake_case) into the Python Visual
"Values" well. Including `fact_row_key` prevents Power BI auto-deduplication:
  1. fact_store_category_monthly[fact_row_key]          (Granularity Key)
  2. dim_product_category[category]                     (Product Category)
  3. dim_product_category[sub_category]                 (Product Sub-Category)
  4. dim_transaction_type[transaction_type]             (Sale vs Return)
  5. fact_store_category_monthly[net_line_total_usd]    (Revenue / Refund Outflow)
  6. fact_store_category_monthly[below_cost_loss_usd]   (Below-Cost Direct Loss)
  7. fact_store_category_monthly[discount_giveaway_usd] (Gross Promo Markdown)

Power BI Desktop automatically injects the selected Values into `dataset`.
"""
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
import seaborn as sns

# Safety guard under Power BI's 150,000-row Python visual cap
df = dataset.copy()
if len(df) > 150_000:
    df = df.iloc[:150_000].copy()

df["product_group"] = df["category"].astype(str) + " | " + df["sub_category"].astype(str)
df["below_cost_loss_usd"] = pd.to_numeric(df["below_cost_loss_usd"], errors="coerce").fillna(0.0)
df["return_refund_usd"] = np.where(
    df["transaction_type"] == "Return",
    pd.to_numeric(df["net_line_total_usd"], errors="coerce").fillna(0.0).abs(),
    0.0,
)
df["total_bleed_usd"] = df["below_cost_loss_usd"] + df["return_refund_usd"]

# Aggregate safely at sub-category grain
pareto = (
    df.groupby("product_group", as_index=False)
    .agg(
        below_cost_loss_usd=("below_cost_loss_usd", "sum"),
        return_refund_usd=("return_refund_usd", "sum"),
        total_bleed_usd=("total_bleed_usd", "sum"),
    )
    .sort_values("below_cost_loss_usd", ascending=False)
    .head(12)
    .reset_index(drop=True)
)

total_below_cost = max(df["below_cost_loss_usd"].sum(), 1e-9)
pareto["cum_pct"] = pareto["below_cost_loss_usd"].cumsum() / total_below_cost * 100.0

# Strict 3-Color Executive Palette: Neutral Grey, Bleed Red, Executive Blue
PALETTE_GREY = "#7F8C8D"
PALETTE_RED = "#C0392B"
PALETTE_BLUE = "#1F4E78"

plt.rcParams["figure.facecolor"] = "white"
plt.rcParams["axes.facecolor"] = "white"
fig, ax1 = plt.subplots(figsize=(10.5, 4.8), dpi=140)

bar_colors = [PALETTE_RED if c <= 83.0 else PALETTE_GREY for c in pareto["cum_pct"]]
x = np.arange(len(pareto))
ax1.bar(x, pareto["below_cost_loss_usd"] / 1e3, color=bar_colors, width=0.68, zorder=3)

ax1.set_xticks(x)
ax1.set_xticklabels(
    [lbl.replace(" | ", "\n") for lbl in pareto["product_group"]],
    rotation=35,
    ha="right",
    fontsize=8,
    color="#2C3E50",
)
ax1.set_ylabel("Below-Cost Loss ($K USD)", fontsize=9.5, fontweight="bold", color=PALETTE_RED)
ax1.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}K"))
ax1.grid(axis="y", linestyle=":", color="#E5E7EB", zorder=0)
ax1.set_axisbelow(True)

ax2 = ax1.twinx()
ax2.plot(x, pareto["cum_pct"], color=PALETTE_BLUE, marker="o", linewidth=2.2, markersize=5, zorder=4)
ax2.axhline(80.0, color=PALETTE_RED, linestyle="--", linewidth=1.2, alpha=0.85)
ax2.set_ylabel("Cumulative Bleed Share (%)", fontsize=9.5, fontweight="bold", color=PALETTE_BLUE)
ax2.set_ylim(0, 108)
ax2.yaxis.set_major_formatter(mtick.PercentFormatter())
ax2.grid(False)

# Borderless executive styling
for ax in (ax1, ax2):
    for spine in ("top", "right", "left", "bottom"):
        ax.spines[spine].set_visible(False)

ax1.set_title(
    "Pareto (80/20): Top Sub-Categories Driving Below-Cost Margin Bleed",
    fontsize=12,
    fontweight="bold",
    color="#1A252F",
    loc="left",
    pad=12,
)
plt.tight_layout()
plt.show()
