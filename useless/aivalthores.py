from contextlib import closing
import re
import time
from bs4 import BeautifulSoup
import pandas as pd
from requests import RequestException, get


def is_good_response(resp):
    content_type = resp.headers.get("Content-Type", "").lower()
    return (
        resp.status_code == 200
        and bool(content_type)
        and "html" in content_type
    )


def simple_get(url, max_retries=3):
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        )
    }
    for attempt in range(max_retries):
        try:
            with closing(get(url, stream=True, headers=headers, timeout=30)) as resp:
                if is_good_response(resp):
                    return resp.content
                print(f"  Attempt {attempt + 1}: HTTP {resp.status_code} for {url}")
                time.sleep(3)
        except RequestException as e:
            print(f"  Attempt {attempt + 1} request error: {e}")
            time.sleep(3)
    return None


COLUMN_MAP = {
    "Adults": "adults_eur", "Erwachsene": "adults_eur", "Adultes": "adults_eur",
    "Children": "kids_eur", "Kinder": "kids_eur", "Enfants": "kids_eur",
    "Youth": "teens_eur", "Jugend": "teens_eur", "Jugendliche": "teens_eur", "Jeunes": "teens_eur",
    "Seniors": "seniors_eur", "Senioren": "seniors_eur",
}


def clean_cells(tag):
    cells = [c.get_text(" ", strip=True) for c in tag.find_all(["th", "td"])]
    while cells and cells[-1] == "":
        cells.pop()
    return cells


# 2. NESTED TABLE SCRAPER
def scrape_nested(t1, season):
    sub_tables = [
        sub for sub in t1.find_all("table")
        if len(sub.find_all(["th", "td"])) > 1
    ]

    rows = []
    for sub in sub_tables:
        cells = clean_cells(sub)
        while cells and cells[0] == "":
            cells.pop(0)
        if cells:
            rows.append(cells)

    days = rows[0]
    df = pd.DataFrame({"days": days})

    for r in rows[1:]:
        if len(r) < 2:
            continue
        category = r[0]
        prices = [p if p != "" else None for p in r[1:]]
        # Pad or trim to match len(days) so it never crashes on missing/extra cells
        prices = (prices + [None] * len(days))[:len(days)]
        df[category] = prices

    df = df.rename(columns=COLUMN_MAP)
    df["season"] = season
    return df


# 1. MAIN SCRAPER
def scraperforsingletable(url, season):
    raw_url = re.sub(r"(/web/\d+)[a-z_]*(?=/https?://)", r"\1id_", url)
    html = simple_get(raw_url) or simple_get(url)
    if not html:
        raise RuntimeError(f"Failed to retrieve HTML: {url}")

    soup = BeautifulSoup(html, "html.parser")

    day_markers = ("1 Day", "2 Days", "6 Days", "1 Tag", "2 Tage", "6 Tage", "1 jour", "2 jours", "6 jours")
    adult_markers = ("Adults", "Erwachsene", "Adultes")

    def is_price_table(t):
        txt = t.get_text(" ", strip=True)
        return any(d in txt for d in day_markers) and any(a in txt for a in adult_markers)

    matches = [
        t for t in soup.find_all("table")
        if is_price_table(t) and not any(is_price_table(child) for child in t.find_all("table"))
    ]
    if not matches:
        raise ValueError(f"No pricing table found on page: {url}")

    t1 = matches[0]

    # Route to nested scraper if inner tables exist
    if len(t1.find_all("table")) > 0:
        df = scrape_nested(t1, season)
    else:
        raw_rows = [
            clean_cells(tr) for tr in t1.find_all("tr")
            if tr.find_parent("table") == t1 and any(clean_cells(tr))
        ]
        headers = raw_rows[0][:]
        if headers[0] == "":
            headers[0] = "days"

        data_rows = [r for r in raw_rows[1:] if len(r) >= 2]
        if len(headers) == len(data_rows[0]) - 1:
            headers = ["days"] + headers

        padded_rows = [(r + [None] * len(headers))[:len(headers)] for r in data_rows]
        df = pd.DataFrame(padded_rows, columns=headers)
        df = df.rename(columns=COLUMN_MAP)
        df["season"] = season

    if not df.empty:
        filename = f"valthorens_{season.replace('/', '')}.csv"
        df.to_csv(filename, index=False)
        print(f"Saved {filename} ({len(df)} rows)")
    return df


def get_season_from_url(url):
    match = re.search(r"/web/(\d{4})(\d{2})", url)
    if not match:
        raise ValueError("No Wayback Machine timestamp found in URL.")

    year, month = int(match.group(1)), int(match.group(2))
    return f"{year}/{year + 1}" if month >= 8 else f"{year - 1}/{year}"


urls = [
    "https://web.archive.org/web/20220125041717/https://www.bergfex.at/val-thorens/preise/",
    "https://web.archive.org/web/20161227150329/http://www.bergfex.at/val-thorens/preise/",
]

for url in urls:
    print(f"Scraping {url} ...")
    df = scraperforsingletable(url, get_season_from_url(url))
    print(df, "\n")
    time.sleep(2)
