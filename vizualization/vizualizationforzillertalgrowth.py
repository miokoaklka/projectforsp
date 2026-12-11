from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

base_dir = Path(__file__).parent

# 1. Load merged Zillertal dataset and keep the new resort size & tourism columns
df = pd.read_csv(base_dir.parent / "zillertal_merged.csv")

growth_cols = [
    "piste_km",
    "lifts",
    "zillertal_winter_arrivals",
    "zillertal_winter_nights",
]

# Start from 2013 (2013/14) where consistent GPS piste_km measurement begins
sub = df.set_index("year").loc[2013:, growth_cols].copy()

# 2. Rebase all 4 series so 2013/14 = 100
indexed = (sub / sub.loc[2013]) * 100

# 3. Calculate average annual growth (%/yr)
# For arrivals & nights we use 2013 -> 2025 annual rate so the 2020/21 COVID near-zero lockdown
# doesn't create a fake +12,000% jump when taking a simple mean of pct_change().
yoy_size = sub[["piste_km", "lifts"]].pct_change(fill_method=None).dropna() * 100

avg_annual = pd.Series({
    "Piste km": yoy_size["piste_km"].mean(),
    "Lifts": yoy_size["lifts"].mean(),
    "Winter\nArrivals": ((sub.loc[2025, "zillertal_winter_arrivals"] / sub.loc[2013, "zillertal_winter_arrivals"]) ** (1 / 12) - 1) * 100,
    "Winter\nNights": ((sub.loc[2025, "zillertal_winter_nights"] / sub.loc[2013, "zillertal_winter_nights"]) ** (1 / 12) - 1) * 100,
})

print("Average annual Zillertal growth (%/yr):\n", avg_annual.round(2))

# 4. Plot: Left = Rebased Cumulative Index (2013 = 100) | Right = Average Annual Growth Bars
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.2), gridspec_kw={"width_ratios": [1.55, 1]})

series_style = [
    ("piste_km", "Piste km (487 → 546 km)", "#B279A2", "o", "-"),
    ("lifts", "Lifts (178 → 181)", "#79706E", "s", "-"),
    ("zillertal_winter_arrivals", "Winter Arrivals (Demand)", "#17BECF", "D", "--"),
    ("zillertal_winter_nights", "Winter Overnight Stays", "#54A24B", "^", "--"),
]

for col, label, color, marker, ls in series_style:
    ax1.plot(indexed.index, indexed[col], linestyle=ls, marker=marker,
             linewidth=2, markersize=4.8, color=color, label=label)

ax1.fill_between(
    indexed.index,
    100,
    indexed["piste_km"],
    color="#B279A2",
    alpha=0.14,
    label="Slope expansion since 2013/14",
)

ax1.axhline(100, color="#999999", linestyle=":", linewidth=1)
ax1.annotate(
    "2020/21 COVID\nhotel lockdown",
    xy=(2020, indexed.loc[2020, "zillertal_winter_arrivals"]),
    xytext=(2016.8, 22),
    fontsize=8.5,
    color="#0F7F8C",
    arrowprops=dict(arrowstyle="->", color="#17BECF", lw=1.1),
)

ax1.set_title("Zillertal Resort Size & Tourism Growth (Rebased: 2013/14 = 100)", fontsize=12, pad=10, loc="left")
ax1.set_xlabel("Season")
ax1.set_ylabel("Index (2013/14 = 100)")
ax1.set_xticks(indexed.index)
ax1.set_xticklabels([f"{y}/{str(y + 1)[2:]}" for y in indexed.index], rotation=45, ha="right", fontsize=9)
ax1.grid(axis="y", linestyle=":", alpha=0.5)
ax1.legend(frameon=False, fontsize=8.5, loc="lower left")

# Right panel: Average annual growth rate (%/yr) across the 4 new resort metrics
x = np.arange(len(avg_annual))
bar_colors = ["#B279A2", "#79706E", "#17BECF", "#54A24B"]
bars = ax2.bar(x, avg_annual.values, width=0.52, color=bar_colors, alpha=0.9)

for i, val in enumerate(avg_annual.values):
    ax2.text(
        i,
        val + 0.04,
        f"+{val:.2f}%/yr",
        ha="center",
        va="bottom",
        fontsize=9.5,
        fontweight="bold",
        color="#222222",
    )

ax2.set_title("Average Annual Resort & Demand Growth (%/yr)", fontsize=12, pad=10, loc="left")
ax2.set_xticks(x)
ax2.set_xticklabels(avg_annual.index, fontsize=9.5)
ax2.set_ylabel("Average Annual Growth (%/yr)")
ax2.set_ylim(0, max(avg_annual.values) + 0.35)
ax2.grid(axis="y", linestyle=":", alpha=0.5)

plt.tight_layout()
plt.savefig(base_dir / "zillertal_resort_growth.png", dpi=200, bbox_inches="tight")
plt.show()

