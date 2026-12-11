from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

base_dir = Path(__file__).parent

# 1. Load the merged Zillertal dataset (prices + piste km + lifts + winter tourism)
zillertal = pd.read_csv(base_dir.parent / "zillertal_merged.csv")

# 2. Load Austria and Eurozone CPI tables and check unique years
at_cpi = pd.read_csv(base_dir / "austria_cpi.csv").rename(columns={"cpi": "Austria_CPI"})
ez_cpi = pd.read_csv(base_dir / "eurozone_cpi.csv").rename(columns={"cpi": "Eurozone_CPI"})
assert at_cpi["year"].is_unique and ez_cpi["year"].is_unique

# 3. Merge everything on 'year'
keep_cols = [
    "year", "season", "3 Days", "6 Days", "12 Days",
    "piste_km", "lifts", "zillertal_winter_arrivals", "zillertal_winter_nights",
]
merged = (
    zillertal[keep_cols]
    .merge(at_cpi, on="year", how="left", validate="one_to_one")
    .merge(ez_cpi, on="year", how="left", validate="one_to_one")
    .set_index("year")
)

# 4. Start comparison at 2013/14 (2013 = 100):
# Between 2012/13 (671 km) and 2013/14 (487 km), Austrian resorts switched to GPS slope measurement,
# so starting in 2013 keeps piste_km consistent across all seasons.
num_cols = [
    "3 Days", "6 Days", "12 Days", "Austria_CPI", "Eurozone_CPI",
    "piste_km", "lifts", "zillertal_winter_arrivals", "zillertal_winter_nights",
]
sub = merged.loc[2013:, num_cols]
indexed = (sub / sub.loc[2013]) * 100

# Total % growth from 2013/14 to 2025/26 (latest season with completed winter tourism numbers)
growth_2013_2025 = ((sub.loc[2025] / sub.loc[2013]) - 1) * 100
print("Total growth from 2013/14 to 2025/26 (%):\n", growth_2013_2025.round(1))

# 5. Plot: Left = Rebased Index over time (2013/14 = 100) | Right = Total % Growth comparison
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.5, 5.5), gridspec_kw={"width_ratios": [1.55, 1]})

# Left panel: Time-series growth index (2013/14 = 100)
ax1.plot(indexed.index, indexed["6 Days"], marker="o", linewidth=2.3, markersize=5,
         color="#F58518", label="6-Day Pass")
ax1.plot(indexed.index, indexed["12 Days"], marker="o", linewidth=1.8, markersize=4.5,
         color="#54A24B", label="12-Day Pass")
ax1.plot(indexed.index, indexed["3 Days"], marker="o", linewidth=1.8, markersize=4.5,
         color="#4C78A8", label="3-Day Pass")

ax1.plot(indexed.index, indexed["Austria_CPI"], linestyle="--", marker="s", linewidth=2, markersize=4.5,
         color="#E45756", label="Austria CPI (Inflation)")
ax1.plot(indexed.index, indexed["piste_km"], linestyle="-.", marker="^", linewidth=2, markersize=5,
         color="#B279A2", label="Piste km (Slopes)")
ax1.plot(indexed.index, indexed["lifts"], linestyle=":", marker="v", linewidth=2, markersize=4.5,
         color="#79706E", label="Lift Count")
ax1.plot(indexed.index, indexed["zillertal_winter_arrivals"], linestyle="--", marker="D", linewidth=1.8, markersize=4.5,
         color="#17BECF", label="Winter Arrivals (Demand)")

ax1.annotate(
    "2020/21 COVID\nhotel lockdown",
    xy=(2020, indexed.loc[2020, "zillertal_winter_arrivals"]),
    xytext=(2017.2, 22),
    fontsize=8.5,
    color="#0F7F8C",
    arrowprops=dict(arrowstyle="->", color="#17BECF", lw=1.1),
)

ax1.axhline(100, color="#999999", linewidth=0.8, linestyle=":")
ax1.set_title("Ski Pass Prices vs. CPI, Resort Size & Demand (2013/14 = 100)", fontsize=12, pad=10, loc="left")
ax1.set_xlabel("Season")
ax1.set_ylabel("Index (2013/14 = 100)")
ax1.set_xticks(indexed.index)
ax1.set_xticklabels([f"{y}/{str(y + 1)[2:]}" for y in indexed.index], rotation=45, ha="right", fontsize=9)
ax1.grid(axis="y", linestyle=":", alpha=0.5)
ax1.legend(frameon=False, fontsize=8.5, ncol=2, loc="upper left")

# Right panel: Horizontal bar chart of total % change (2013/14 -> 2025/26)
bar_items = [
    ("Lift Count", growth_2013_2025["lifts"], "#79706E"),
    ("Winter Nights", growth_2013_2025["zillertal_winter_nights"], "#76B7B2"),
    ("Piste km (Slopes)", growth_2013_2025["piste_km"], "#B279A2"),
    ("Winter Arrivals", growth_2013_2025["zillertal_winter_arrivals"], "#17BECF"),
    ("Eurozone CPI", growth_2013_2025["Eurozone_CPI"], "#9D755D"),
    ("Austria CPI", growth_2013_2025["Austria_CPI"], "#E45756"),
    ("6-Day Pass", growth_2013_2025["6 Days"], "#F58518"),
    ("3-Day Pass", growth_2013_2025["3 Days"], "#4C78A8"),
    ("12-Day Pass", growth_2013_2025["12 Days"], "#54A24B"),
]

labels = [item[0] for item in bar_items]
values = [item[1] for item in bar_items]
colors = [item[2] for item in bar_items]

bars = ax2.barh(labels, values, color=colors, height=0.62, alpha=0.9)
ax2.set_title("Total Growth: 2013/14 to 2025/26 (%)", fontsize=12, pad=10, loc="left")
ax2.set_xlabel("Cumulative Change (%)")
ax2.set_xlim(0, max(values) + 16)
ax2.grid(axis="x", linestyle=":", alpha=0.5)

for bar, val in zip(bars, values):
    ax2.text(
        val + 1.3,
        bar.get_y() + bar.get_height() / 2,
        f"+{val:.1f}%",
        va="center",
        ha="left",
        fontsize=9,
        fontweight="bold",
        color="#222222",
    )

plt.tight_layout()
plt.savefig(base_dir / "resort_growth_vs_cpi_and_passes.png", dpi=200, bbox_inches="tight")
plt.show()
