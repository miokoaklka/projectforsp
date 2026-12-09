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


frames = []
folder = Path("/Users/mikolajg/Programming/SP/project/data on skipass prices/zilertalprices")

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
print(result)

result.to_csv("/Users/mikolajg/Programming/SP/project/result.csv")
