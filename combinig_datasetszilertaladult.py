import re
from pathlib import Path
import pandas as pd


def clean_price(val):
    if pd.isna(val):
        return float("nan")
    s = str(val).replace("‚Ç¨", "").replace(",Ç¨", "").replace("€", "")
    s = s.replace(" ", "").replace("\xa0", "").replace(",", ".")
    s = re.sub(r"[^\d.]", "", s)
    return float(s) if s else float("nan")


def cleaner(df, seson):
    df = df[["days", "adults_eur"]].copy()
    words = df["days"].astype(str).str.strip().str.split().str.len()
    df = df[words <= 2]
    df["days"] = df["days"].astype(str).str.strip().str.split().str[0]

    df = df[df["days"].str.isdigit()]
    df["adults_eur"] = df["adults_eur"].apply(clean_price)  # Clean prices to floats
    df = df.set_index("days")[["adults_eur"]]
    df = df.rename(columns={"adults_eur": f"season {seson}"})

    return df


base_dir = Path(__file__).parent
frames = []
folder = base_dir / "data on skipass prices/zilertalprices"

for path in sorted(folder.glob("*.csv")):
    try:
        seson = path.stem.split("_")[-1]
        df = pd.read_csv(path)
        frames.append(cleaner(df, seson))
    except Exception as e:
        print(f"skipped {path.name}: {e}")
        continue

result = pd.concat(frames, axis=1)
result.index = result.index.astype(int)
result = result.sort_index()

# Transpose so each row is one winter season, and extract the 4-digit start year
prices_by_year = result.T.copy()
prices_by_year.columns = [f"{d} Days" for d in prices_by_year.columns]
prices_by_year["year"] = [int(re.search(r"(\d{4})", idx).group(1)) for idx in prices_by_year.index]
prices_by_year["season"] = [f"{y}/{y + 1}" for y in prices_by_year["year"]]

# Load resort size (piste km & lifts) and winter tourism demand (arrivals & nights)
size_df = pd.read_csv(base_dir / "scrapers/zillertal_resort_size.csv")[["year", "piste_km", "lifts"]]
demand_df = pd.read_csv(base_dir / "scrapers/zillertal_winter_tourism.csv")[
    ["year", "zillertal_winter_arrivals", "zillertal_winter_nights"]
]

# Merge prices, resort size, and winter demand on 'year'
merged = (
    prices_by_year
    .merge(size_df, on="year", how="left", validate="one_to_one")
    .merge(demand_df, on="year", how="left", validate="one_to_one")
)

# Put season, year, size, and demand first, followed by the 1..21 day pass prices
front_cols = ["season", "year", "piste_km", "lifts", "zillertal_winter_arrivals", "zillertal_winter_nights"]
price_cols = [f"{d} Days" for d in result.index]
merged = merged[front_cols + price_cols].sort_values("year").reset_index(drop=True)

print(merged[["season", "year", "piste_km", "lifts", "zillertal_winter_arrivals", "zillertal_winter_nights", "3 Days", "6 Days", "12 Days"]].to_string(index=False))

merged.to_csv(base_dir / "zillertal_merged.csv", index=False)
