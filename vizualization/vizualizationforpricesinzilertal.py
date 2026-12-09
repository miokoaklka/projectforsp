import re
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# 1. Load your cleaned dataset
df = pd.read_csv("zilertalpricesformated.csv")

# 2. Keep only 3, 6, and 12 days, set 'days' as index, and drop empty columns (like col S)
sub = (
    df[df["days"].isin([3, 6, 12])]
    .set_index("days")
    .dropna(axis=1, how="all")
)

# 3. Transpose so seasons are rows (x-axis) and 3, 6, 12 days are columns (lines)
plot_df = sub.T





# 5. Drop any season (year) that has missing data (removes 2002/03 and 2006/07)
plot_df = plot_df.dropna()

# 6. Format numeric start years and column names
obs_df = plot_df.copy()
obs_df.index = [int(re.search(r"(\d{4})", str(col)).group(1)) for col in obs_df.index]
obs_df.columns = [f"{int(d)} Days" for d in obs_df.columns]

# 7. Compute YoY % price change across consecutive complete seasons (2012/13–2026/27)
pct_change = obs_df.pct_change().dropna() * 100

# 8. Compute correlation between pass types & correlation over time
corr_matrix = pct_change.corr()
year_corr = pct_change.apply(lambda s: s.corr(pd.Series(pct_change.index, index=pct_change.index)))

# 9. Clean, minimalist 2-panel plot
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 4.8), gridspec_kw={"width_ratios": [1.6, 1]})

colors = ["#4C78A8", "#F58518", "#54A24B"]
for col, c in zip(pct_change.columns, colors):
    ax1.plot(pct_change.index, pct_change[col], marker="o", linewidth=1.8, markersize=5, color=c, label=col)

# Subtle trendline for 6 Days YoY % change across time
m, b = np.polyfit(pct_change.index, pct_change["6 Days"].values, 1)
ax1.plot(
    pct_change.index,
    m * pct_change.index + b,
    linestyle="--",
    color="#555555",
    linewidth=1.3,
    label=f"6-Day trend (r = {year_corr['6 Days']:.2f} vs. year)",
)

ax1.set_title("Annual Price Change (%) Across Complete Seasons (2012/13–2026/27)", fontsize=11.5, pad=10, loc="left")
ax1.set_xlabel("Season")
ax1.set_ylabel("YoY Price Change (%)")
ax1.set_xticks(pct_change.index)
ax1.set_xticklabels([f"{y}/{str(y + 1)[2:]}" for y in pct_change.index], rotation=45, ha="right", fontsize=9)
ax1.grid(axis="y", linestyle=":", alpha=0.5)
ax1.legend(frameon=False, fontsize=9)

# Panel 2: Correlation heatmap of YoY % changes across pass durations
im = ax2.imshow(corr_matrix.values, cmap="Blues", vmin=0.85, vmax=1.0)
ax2.set_title("Correlation of Annual Changes", fontsize=11.5, pad=10, loc="left")
ax2.set_xticks(range(len(corr_matrix.columns)))
ax2.set_yticks(range(len(corr_matrix.index)))
ax2.set_xticklabels(corr_matrix.columns, fontsize=10)
ax2.set_yticklabels(corr_matrix.index, fontsize=10)
ax2.spines["left"].set_visible(False)
ax2.spines["bottom"].set_visible(False)

for i in range(len(corr_matrix)):
    for j in range(len(corr_matrix)):
        val = corr_matrix.iloc[i, j]
        ax2.text(
            j, i, f"{val:.2f}", ha="center", va="center", fontsize=11,
            color="white" if val > 0.95 else "#222222", fontweight="bold"
        )

plt.colorbar(im, ax=ax2, fraction=0.046, pad=0.04, label="Pearson r")
plt.tight_layout()
plt.savefig("zillertal_complete_years.png", dpi=200, bbox_inches="tight")
plt.show()
