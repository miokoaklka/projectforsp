import re
import pandas as pd
import matplotlib.pyplot as plt

# 1. Load and clean Zillertal ski pass prices (2012/13 onward)
df = pd.read_csv("zilertalpricesformated.csv")
sub = df[df["days"].isin([3, 6, 12])].set_index("days").dropna(axis=1, how="all")
plot_df = sub.T

def clean_price(val):
    if pd.isna(val):
        return float("nan")
    s = str(val).replace("‚Ç¨", "").replace(",Ç¨", "").replace("€", "")
    s = s.replace(" ", "").replace("\xa0", "").replace(",", ".")
    s = re.sub(r"[^\d.]", "", s)
    return float(s) if s else float("nan")

plot_df = plot_df.map(clean_price)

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
    .merge(ez_cpi, on="year", how="left", validate="one_to_one", indicator=True)
    .set_index("year")
)
print("Merge check:\n", merged["_merge"].value_counts())
merged = merged.drop(columns=["_merge"])

# 4. Calculate YoY % change for BOTH ski passes and CPIs
yoy = merged.pct_change(fill_method=None).dropna() * 100

# 5. Plot both changes together + correlation heatmap
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.2), gridspec_kw={"width_ratios": [1.55, 1]})

# Solid lines: Ski pass YoY % changes
for col, color in [("3 Days", "#4C78A8"), ("6 Days", "#F58518"), ("12 Days", "#54A24B")]:
    ax1.plot(yoy.index, yoy[col], marker="o", linewidth=2, markersize=5, color=color, label=col)

# Dashed lines: Austria & Eurozone annual inflation (%)
ax1.plot(yoy.index, yoy["Austria_CPI"], linestyle="--", marker="s", linewidth=2, markersize=5,
         color="#E45756", label="Austria CPI (Inflation)")
ax1.plot(yoy.index, yoy["Eurozone_CPI"], linestyle="--", marker="^", linewidth=2, markersize=5,
         color="#79706E", label="Eurozone CPI (Inflation)")

ax1.set_title("Zillertal Ski Pass Hikes vs. Inflation (YoY % Change)", fontsize=12, pad=10, loc="left")
ax1.set_xlabel("Season / Year")
ax1.set_ylabel("Year-over-Year Change (%)")
ax1.set_xticks(yoy.index)
ax1.set_xticklabels([f"{y}/{str(y + 1)[2:]}" for y in yoy.index], rotation=45, ha="right", fontsize=9)
ax1.grid(axis="y", linestyle=":", alpha=0.5)
ax1.legend(frameon=False, fontsize=9, ncol=2)

# Panel 2: Correlation heatmap across all 5 series
corr_matrix = yoy.corr()
labels = ["3 Days", "6 Days", "12 Days", "Austria\nCPI", "Eurozone\nCPI"]

im = ax2.imshow(corr_matrix.values, cmap="Blues", vmin=0.0, vmax=1.0)
ax2.set_title("Correlation of YoY % Changes", fontsize=12, pad=10, loc="left")
ax2.set_xticks(range(len(labels)))
ax2.set_yticks(range(len(labels)))
ax2.set_xticklabels(labels, fontsize=9)
ax2.set_yticklabels(labels, fontsize=9)
ax2.spines["left"].set_visible(False)
ax2.spines["bottom"].set_visible(False)

for i in range(len(corr_matrix)):
    for j in range(len(corr_matrix)):
        val = corr_matrix.iloc[i, j]
        ax2.text(
            j, i, f"{val:.2f}", ha="center", va="center", fontsize=10,
            color="white" if val > 0.65 else "#222222", fontweight="bold"
        )

plt.colorbar(im, ax=ax2, fraction=0.046, pad=0.04, label="Pearson r")
plt.tight_layout()
plt.savefig("passes_vs_cpi_plot.png", dpi=200, bbox_inches="tight")
plt.show()
