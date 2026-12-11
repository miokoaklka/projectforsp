from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

base_dir = Path(__file__).parent

# 1. Load merged Zillertal data (prices + piste_km + lifts + winter tourism)
zillertal = pd.read_csv(base_dir.parent / "zillertal_merged.csv")

# 2. Load Austria & Eurozone CPI files and check unique years
at_cpi = pd.read_csv(base_dir / "austria_cpi.csv").rename(columns={"cpi": "Austria_CPI"})
ez_cpi = pd.read_csv(base_dir / "eurozone_cpi.csv").rename(columns={"cpi": "Eurozone_CPI"})
assert at_cpi["year"].is_unique and ez_cpi["year"].is_unique

# 3. Merge on 'year' and start from 2013/14 (consistent GPS piste_km measurement)
cols = [
    "year", "3 Days", "6 Days", "12 Days",
    "piste_km", "lifts", "zillertal_winter_arrivals",
]
merged = (
    zillertal[cols]
    .merge(at_cpi, on="year", how="left", validate="one_to_one")
    .merge(ez_cpi, on="year", how="left", validate="one_to_one")
    .set_index("year")
    .loc[2013:]
)

# 4. Rebase to 2013/14 = 100 and build combined benchmark (Austria CPI * Piste km growth)
indexed = (merged / merged.loc[2013]) * 100
indexed["CPI_plus_Piste"] = (indexed["Austria_CPI"] * indexed["piste_km"]) / 100

# Average annual YoY growth (%/yr) from 2013/14 to 2026/27
passes = ["3 Days", "6 Days", "12 Days"]
yoy_cols = passes + ["Austria_CPI", "Eurozone_CPI", "piste_km", "lifts"]
yoy = merged[yoy_cols].pct_change(fill_method=None).dropna() * 100
avg_yoy = yoy.mean()

# Smooth annual growth of winter guest arrivals (2013/14 -> 2025/26, avoiding 2020 COVID division jump)
arrivals_yr = ((merged.loc[2025, "zillertal_winter_arrivals"] / merged.loc[2013, "zillertal_winter_arrivals"]) ** (1 / 12) - 1) * 100

at_avg = avg_yoy["Austria_CPI"]
ez_avg = avg_yoy["Eurozone_CPI"]
piste_avg = avg_yoy["piste_km"]
above_cpi_only = avg_yoy[passes] - at_avg
above_cpi_and_piste = avg_yoy[passes] - at_avg - piste_avg

print("Average annual hike above Austria CPI only (%/yr):\n", above_cpi_only.round(2))
print("\nAverage annual hike above BOTH Austria CPI and Piste km growth (%/yr):\n", above_cpi_and_piste.round(2))

# 5. Plot: Left = Cumulative Index with 2 shaded gaps | Right = 3-Part Stacked Bar Decomposition
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.5, 5.4), gridspec_kw={"width_ratios": [1.55, 1]})

for col, color in [("3 Days", "#4C78A8"), ("6 Days", "#F58518"), ("12 Days", "#54A24B")]:
    ax1.plot(indexed.index, indexed[col], marker="o", linewidth=2, markersize=4.5, color=color, label=col)

ax1.plot(indexed.index, indexed["CPI_plus_Piste"], linestyle="-.", marker="^", linewidth=2, markersize=4.5,
         color="#B279A2", label="Austria CPI + Piste km Growth")
ax1.plot(indexed.index, indexed["Austria_CPI"], linestyle="--", marker="s", linewidth=2, markersize=4.5,
         color="#E45756", label="Austria CPI (2013 = 100)")
ax1.plot(indexed.index, indexed["Eurozone_CPI"], linestyle=":", marker="d", linewidth=1.8, markersize=4,
         color="#79706E", label="Eurozone CPI (2013 = 100)")

# Shade part explained by piste km expansion vs. pure excess above both (for 6-Day pass)
ax1.fill_between(
    indexed.index,
    indexed["Austria_CPI"],
    indexed["CPI_plus_Piste"],
    color="#B279A2",
    alpha=0.16,
    label="Explained by Piste km growth",
)
ax1.fill_between(
    indexed.index,
    indexed["CPI_plus_Piste"],
    indexed["6 Days"],
    where=(indexed["6 Days"] >= indexed["CPI_plus_Piste"]),
    interpolate=True,
    color="#F58518",
    alpha=0.16,
    label="6-Day gap above CPI + Piste km",
)

ax1.set_title("Cumulative Growth Since 2013/14 (Rebased: 2013 = 100)", fontsize=12, pad=10, loc="left")
ax1.set_xlabel("Season")
ax1.set_ylabel("Index (2013/14 = 100)")
ax1.set_xticks(indexed.index)
ax1.set_xticklabels([f"{y}/{str(y + 1)[2:]}" for y in indexed.index], rotation=45, ha="right", fontsize=9)
ax1.grid(axis="y", linestyle=":", alpha=0.5)
ax1.legend(frameon=False, fontsize=8.3, loc="upper left")

# Right panel: 3-part stacked bar (Austria CPI + Piste km growth + Remaining real excess)
x = np.arange(len(passes))
width = 0.54

cpi_bars = [at_avg] * len(passes)
piste_bars = [piste_avg] * len(passes)
excess_bars = above_cpi_and_piste.values

ax2.bar(x, cpi_bars, width, color="#E45756", alpha=0.88, label=f"Austria CPI ({at_avg:.2f}%/yr)")
ax2.bar(x, piste_bars, width, bottom=cpi_bars, color="#B279A2", alpha=0.9, label=f"Piste km Growth (+{piste_avg:.2f}%/yr)")
ax2.bar(x, excess_bars, width, bottom=np.array(cpi_bars) + np.array(piste_bars),
        color="#4C78A8", alpha=0.92, label="Above CPI + Piste km")

ax2.axhline(ez_avg, color="#79706E", linestyle="--", linewidth=1.2, label=f"Eurozone CPI ({ez_avg:.2f}%/yr)")
ax2.axhline(arrivals_yr, color="#17BECF", linestyle=":", linewidth=1.5, label=f"Winter Arrivals (+{arrivals_yr:.2f}%/yr)")

for i, p in enumerate(passes):
    tot = avg_yoy[p]
    exc = above_cpi_and_piste[p]
    ax2.text(i, at_avg / 2, f"{at_avg:.2f}%\nCPI", ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")
    ax2.text(i, at_avg + piste_avg / 2, f"+{piste_avg:.2f}% km", ha="center", va="center", color="white", fontsize=8, fontweight="bold")
    ax2.text(i, at_avg + piste_avg + exc / 2, f"+{exc:.2f}%", ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")
    ax2.text(i, tot + 0.14, f"Total: {tot:.2f}%/yr", ha="center", va="bottom", color="#222222", fontsize=9.5, fontweight="bold")

ax2.set_title("Average Annual Increase: CPI vs. Size vs. Excess", fontsize=12, pad=10, loc="left")
ax2.set_xticks(x)
ax2.set_xticklabels(passes, fontsize=10)
ax2.set_ylabel("Average Annual Growth (%/yr)")
ax2.set_ylim(0, max(avg_yoy[passes]) + 2.2)
ax2.grid(axis="y", linestyle=":", alpha=0.5)
ax2.legend(frameon=False, fontsize=8.2, loc="upper left", ncol=2)

plt.tight_layout()
plt.savefig(base_dir / "above_cpi_and_growth_diagram.png", dpi=200, bbox_inches="tight")
plt.show()
