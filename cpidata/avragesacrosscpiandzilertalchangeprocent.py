from pathlib import Path
import re
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# 1. Locate and load Zillertal ski pass prices
for candidate in [
    Path("zilertalpricesformated.csv"),
    Path("../zilertalpricesformated.csv"),
    Path("../vizualization/zilertalpricesformated.csv"),
]:
    if candidate.exists():
        csv_path = candidate
        break
else:
    raise FileNotFoundError("Could not find zilertalpricesformated.csv")

df = pd.read_csv(csv_path)
sub = df[df["days"].isin([3, 6, 12])].set_index("days").dropna(axis=1, how="all")
plot_df = sub.T



obs_df = plot_df.copy()
obs_df.index = [int(re.search(r"(\d{4})", str(col)).group(1)) for col in obs_df.index]
obs_df.columns = [f"{int(d)} Days" for d in obs_df.columns]
obs_df = obs_df.loc[2012:]

# 2. Load the two CPI files and verify unique year keys
at_cpi = pd.read_csv("austria_cpi.csv").rename(columns={"cpi": "Austria_CPI"})
ez_cpi = pd.read_csv("eurozone_cpi.csv").rename(columns={"cpi": "Eurozone_CPI"})
assert at_cpi["year"].is_unique and ez_cpi["year"].is_unique

# 3. Merge all three tables on 'year'
merged = (
    obs_df.reset_index().rename(columns={"index": "year"})
    .merge(at_cpi, on="year", how="left", validate="one_to_one")
    .merge(ez_cpi, on="year", how="left", validate="one_to_one")
    .set_index("year")
)

# 4. Calculate rebased index (2012 = 100) and average annual growth above CPI
indexed = (merged / merged.loc[2012]) * 100

yoy = merged.pct_change(fill_method=None).dropna() * 100
avg_yoy = yoy.mean()
passes = ["3 Days", "6 Days", "12 Days"]
at_avg = avg_yoy["Austria_CPI"]
ez_avg = avg_yoy["Eurozone_CPI"]
excess_at = avg_yoy[passes] - at_avg
excess_ez = avg_yoy[passes] - ez_avg

print("Average annual growth above Austria CPI (%/yr):\n", excess_at.round(2))
print("\nAverage annual growth above Eurozone CPI (%/yr):\n", excess_ez.round(2))

# 5. Plot: Left = Shaded Cumulative Index | Right = Stacked Bar Decomposition
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.2), gridspec_kw={"width_ratios": [1.55, 1]})

for col, color in [("3 Days", "#4C78A8"), ("6 Days", "#F58518"), ("12 Days", "#54A24B")]:
    ax1.plot(indexed.index, indexed[col], marker="o", linewidth=2, markersize=4.5, color=color, label=col)

ax1.plot(indexed.index, indexed["Austria_CPI"], linestyle="--", marker="s", linewidth=2, markersize=4.5,
         color="#E45756", label="Austria CPI (2012 = 100)")
ax1.plot(indexed.index, indexed["Eurozone_CPI"], linestyle="--", marker="^", linewidth=2, markersize=4.5,
         color="#79706E", label="Eurozone CPI (2012 = 100)")

ax1.fill_between(
    indexed.index,
    indexed["Austria_CPI"],
    indexed["6 Days"],
    color="#F58518",
    alpha=0.12,
    label="Gap above Austria CPI (6 Days)",
)

ax1.set_title("Cumulative Growth Since 2012/13 (Rebased: 2012 = 100)", fontsize=12, pad=10, loc="left")
ax1.set_xlabel("Season / Year")
ax1.set_ylabel("Index (2012/13 = 100)")
ax1.set_xticks(indexed.index)
ax1.set_xticklabels([f"{y}/{str(y + 1)[2:]}" for y in indexed.index], rotation=45, ha="right", fontsize=9)
ax1.grid(axis="y", linestyle=":", alpha=0.5)
ax1.legend(frameon=False, fontsize=8.5, loc="upper left")

x = np.arange(len(passes))
width = 0.52

ax2.bar(x, [at_avg] * len(passes), width, color="#E45756", alpha=0.85, label=f"Austria CPI ({at_avg:.2f}%/yr)")
ax2.bar(x, excess_at.values, width, bottom=[at_avg] * len(passes), color="#4C78A8", label="Excess Above Austria CPI")
ax2.axhline(ez_avg, color="#79706E", linestyle="--", linewidth=1.3, label=f"Eurozone CPI ({ez_avg:.2f}%/yr)")

for i, p in enumerate(passes):
    tot = avg_yoy[p]
    exc = excess_at[p]
    ax2.text(i, at_avg / 2, f"{at_avg:.2f}%\nCPI", ha="center", va="center", color="white", fontsize=9, fontweight="bold")
    ax2.text(i, at_avg + exc / 2, f"+{exc:.2f}%\nabove CPI", ha="center", va="center", color="white", fontsize=9, fontweight="bold")
    ax2.text(i, tot + 0.15, f"Total: {tot:.2f}%/yr", ha="center", va="bottom", color="#222222", fontsize=9.5, fontweight="bold")

ax2.set_title("Average Annual Increase: Inflation vs. Above CPI", fontsize=12, pad=10, loc="left")
ax2.set_xticks(x)
ax2.set_xticklabels(passes, fontsize=10)
ax2.set_ylabel("Average Annual Growth (%/yr)")
ax2.set_ylim(0, max(avg_yoy[passes]) + 1.9)
ax2.grid(axis="y", linestyle=":", alpha=0.5)
ax2.legend(frameon=False, fontsize=8.5, loc="upper left")

plt.tight_layout()
plt.savefig("above_cpi_diagram.png", dpi=200, bbox_inches="tight")
plt.show()
