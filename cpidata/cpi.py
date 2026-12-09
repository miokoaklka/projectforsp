import pandas as pd

files = {
    "austria_cpi.csv": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=CP0000ATM086NEST",
    "eurozone_cpi.csv": "https://fred.stlouisfed.org/graph/fredgraph.csv?id=CP0000EZ19M086NEST",
}

for filename, url in files.items():
    df = pd.read_csv(url)
    df.columns = ["date", "cpi"]
    df["year"] = pd.to_datetime(df["date"]).dt.year
    df["cpi"] = pd.to_numeric(df["cpi"], errors="coerce")

    annual = df.dropna(subset=["cpi"]).groupby("year", as_index=False)["cpi"].mean()
    annual.to_csv(filename, index=False)
    print(f"Saved {filename} ({len(annual)} rows)")
