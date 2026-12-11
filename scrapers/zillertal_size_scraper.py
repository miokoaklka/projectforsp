from contextlib import closing
from pathlib import Path
import re
import time
from bs4 import BeautifulSoup
import pandas as pd
from requests import RequestException, get

# Archived Wayback Machine pages from our Zillertal price scraper + current 2026/2027 page
SEASONS = [
    ("2012/2013", "https://web.archive.org/web/20130121101744/http://www.zillertal.at/de/winter/ski-board/superskipass/"),
    ("2013/2014", "https://web.archive.org/web/20140217025736/http://www.zillertal.at/de/winter/ski-board/superskipass/preise"),
    ("2014/2015", "https://web.archive.org/web/20150122231742/http://www.zillertal.at/de/winter/ski-board/superskipass/preise/"),
    ("2015/2016", "https://web.archive.org/web/20160331122746/http://www.zillertal.at/tipps/winter/zillertaler-superskipass.html"),
    ("2016/2017", "https://web.archive.org/web/20170306170527/https://www.zillertal.at/tipps/winter/zillertaler-superskipass.html"),
    ("2017/2018", "https://web.archive.org/web/20180512014223/https://www.zillertal.at/tipps/winter/zillertaler-superskipass.html"),
    ("2018/2019", "https://web.archive.org/web/20190717055653/https://www.zillertal.at/tipps/winter/zillertaler-superskipass.html"),
    ("2019/2020", "https://web.archive.org/web/20191207161500/https://www.zillertal.at/tipps/winter/zillertaler-superskipass.html"),
    ("2020/2021", "https://web.archive.org/web/20201007123027/https://www.zillertal.at/winter/urlaub/superskipass.html"),
    ("2021/2022", "https://web.archive.org/web/20220117094250/https://www.zillertal.at/winter/urlaub/zillertaler-superskipass.html"),
    ("2022/2023", "https://web.archive.org/web/20230129053646/https://www.zillertal.at/winter/urlaub/zillertaler-superskipass.html"),
    ("2023/2024", "https://web.archive.org/web/20240228093607/https://www.zillertal.at/winter/urlaub/zillertaler-superskipass.html"),
    ("2024/2025", "https://web.archive.org/web/20241203162655/https://www.zillertal.at/winter/urlaub/zillertaler-superskipass.html"),
    ("2025/2026", "https://web.archive.org/web/20251008120100/https://www.zillertal.at/winter/urlaub/zillertaler-superskipass.html"),
    ("2026/2027", "https://www.zillertal.at/winter/urlaub/zillertaler-superskipass.html"),
]


def is_good_response(resp):
    content_type = resp.headers.get("Content-Type", "").lower()
    return resp.status_code == 200 and "html" in content_type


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
            with closing(get(url, stream=True, headers=headers, timeout=25)) as resp:
                if is_good_response(resp):
                    return resp.content
        except RequestException as e:
            print(f"  Attempt {attempt + 1} error: {e}")
        time.sleep(3 * (attempt + 1))
    return None


def find_piste_km(text):
    # Match numbers like "546 Pistenkilometer", "535 Pisten-km", or "487 bestens präparierten Pistenkilometern"
    matches = re.findall(
        r"\b(\d{3})\s*(?:bestens\s+präparierte[n]?\s+)?(?:Pistenkilometer\w*|Pisten-km|km\s+Pisten)",
        text,
        flags=re.IGNORECASE,
    )
    for m in matches:
        val = int(m)
        # Filter to Zillertal valley range (ignores single sub-areas like 133 km or Tirol Snow Card 4.000 km)
        if 400 <= val <= 750:
            return val
    return None


def find_lifts(text):
    # Match numbers like "181 Liftanlagen", "180 Anlagen", or "178 Liften"
    matches = re.findall(
        r"\b(\d{3})\s*(?:moderne[n]?\s+)?(?:Liftanlagen|Anlagen|Lifte\w*)",
        text,
        flags=re.IGNORECASE,
    )
    for m in matches:
        val = int(m)
        # Filter to Zillertal valley range (ignores single sub-areas like 53 lifts or Tirol Snow Card 1.133 lifts)
        if 150 <= val <= 220:
            return val
    return None


rows = []
for season, url in SEASONS:
    start_year = int(season.split("/")[0])
    print(f"[{season}] Fetching page...")
    html = simple_get(url)

    if not html:
        print(f"[{season}] Failed to fetch HTML, skipping.")
        continue

    soup = BeautifulSoup(html, "html.parser")
    page_text = soup.get_text(" ", strip=True)

    piste_km = find_piste_km(page_text)
    lifts = find_lifts(page_text)
    print(f"  -> piste_km={piste_km}, lifts={lifts}")

    rows.append({
        "season": season,
        "year": start_year,
        "piste_km": piste_km,
        "lifts": lifts,
        "source_url": url,
    })

    time.sleep(2)  # pause for Wayback Machine

df = pd.DataFrame(rows)
out_path = Path(__file__).parent / "zillertal_resort_size.csv"
df.to_csv(out_path, index=False)
print(f"\nSaved {out_path.name} ({len(df)} rows)")
print(df[["season", "year", "piste_km", "lifts"]].to_string(index=False))
