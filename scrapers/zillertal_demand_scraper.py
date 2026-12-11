from contextlib import closing
from pathlib import Path
from bs4 import BeautifulSoup
import pandas as pd
from requests import RequestException, get

URL = "https://statistik.tirol.gv.at/homepage/tourismus/zr_ank_nacht_tvb/index.html"

# The 4 tourism associations (TVBs) that make up the Zillertal valley
ZILLERTAL_TVBS = [
    "Mayrhofen",
    "Tux - Finkenberg",
    "Zell-Gerlos, Zillertal Arena",
    "Erste Ferienreg.im Zillertal",
]


def is_good_response(resp):
    content_type = resp.headers.get("Content-Type", "").lower()
    return resp.status_code == 200 and "html" in content_type


def simple_get(url):
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        )
    }
    try:
        with closing(get(url, stream=True, headers=headers, timeout=20)) as resp:
            if is_good_response(resp):
                return resp.content
    except RequestException as e:
        print(f"Request error: {e}")
    return None


def clean_num(text):
    # Remove Austrian thousand dots (e.g. "1.292.404" -> 1292404); missing "·" becomes None
    s = str(text).replace(".", "").strip()
    return int(s) if s.isdigit() else None


html = simple_get(URL)
if not html:
    raise RuntimeError("Could not download Tirol tourism table.")

soup = BeautifulSoup(html, "html.parser")

# Store monthly numbers per TVB and year so we can sum each winter season (Nov-Apr)
monthly_data = {}

for heading in soup.find_all(["h2", "h3", "h4"]):
    title = heading.get_text(" ", strip=True)
    matched_tvb = None
    for tvb in ZILLERTAL_TVBS:
        if tvb in title:
            matched_tvb = tvb
            break

    if not matched_tvb:
        continue

    table = heading.find_next("table")
    monthly_data[matched_tvb] = {}

    for tr in table.find_all("tr"):
        cols = [c.get_text(" ", strip=True) for c in tr.find_all(["th", "td"])]
        # Data rows start with a 4-digit year and have 27 columns:
        # col 0 = year, cols 1..13 = arrivals (total + Jan..Dec), cols 14..26 = nights (total + Jan..Dec)
        if len(cols) == 27 and cols[0].isdigit():
            year = int(cols[0])
            monthly_data[matched_tvb][year] = {
                "arr_jan_apr": [clean_num(cols[m]) for m in [2, 3, 4, 5]],
                "arr_nov_dec": [clean_num(cols[m]) for m in [12, 13]],
                "nights_jan_apr": [clean_num(cols[m]) for m in [15, 16, 17, 18]],
                "nights_nov_dec": [clean_num(cols[m]) for m in [25, 26]],
            }

# Build winter seasons: Winter Y/(Y+1) = Nov & Dec of year Y + Jan, Feb, Mar, Apr of year Y+1
rows = []
for start_year in range(2000, 2026):
    end_year = start_year + 1
    season = f"{start_year}/{end_year}"

    total_arrivals = 0
    total_nights = 0
    row = {"season": season, "year": start_year}

    for tvb in ZILLERTAL_TVBS:
        y1 = monthly_data[tvb].get(start_year)
        y2 = monthly_data[tvb].get(end_year)
        if not y1 or not y2:
            continue

        arr_months = y1["arr_nov_dec"] + y2["arr_jan_apr"]
        night_months = y1["nights_nov_dec"] + y2["nights_jan_apr"]

        if None in arr_months or None in night_months:
            continue

        tvb_arr = sum(arr_months)
        tvb_nights = sum(night_months)

        short_name = tvb.split(",")[0].split(".")[0].replace("-", "_").replace(" ", "_").lower()
        while "__" in short_name:
            short_name = short_name.replace("__", "_")
        row[f"{short_name}_nights"] = tvb_nights

        total_arrivals += tvb_arr
        total_nights += tvb_nights

    row["zillertal_winter_arrivals"] = total_arrivals
    row["zillertal_winter_nights"] = total_nights
    rows.append(row)

df = pd.DataFrame(rows)
out_path = Path(__file__).parent / "zillertal_winter_tourism.csv"
df.to_csv(out_path, index=False)
print(f"Saved {out_path.name} ({len(df)} winter seasons)")
print(df.tail(15).to_string(index=False))
