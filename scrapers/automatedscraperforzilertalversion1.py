from contextlib import closing
import time
from bs4 import BeautifulSoup
import pandas as pd
from requests import RequestException, get


# (season, url, table_index) starting from 2012_2013
SEASONS = [
    ("2012_2013", "https://web.archive.org/web/20121127212307/http://www.zillertal.at/de/winter/ski-board/superskipass/preise", 1),
    ("2013_2014", "https://web.archive.org/web/20131128064630/http://www.zillertal.at/de/winter/ski-board/superskipass/preise", 1),
    ("2014_2015", "https://web.archive.org/web/20141021075215/http://www.zillertal.at/de/winter/ski-board/superskipass/preise", 1),
    ("2015_2016", "https://web.archive.org/web/20160331122746/http://www.zillertal.at/tipps/winter/zillertaler-superskipass.html", 1),
    ("2016_2017", "https://web.archive.org/web/20170306170527/https://www.zillertal.at/tipps/winter/zillertaler-superskipass.html", 1),
    ("2017_2018", "https://web.archive.org/web/20180512014223/https://www.zillertal.at/tipps/winter/zillertaler-superskipass.html", 1),
    ("2018_2019", "https://web.archive.org/web/20190717055653/https://www.zillertal.at/tipps/winter/zillertaler-superskipass.html", 1),
    ("2019_2020", "https://web.archive.org/web/20191207161500/https://www.zillertal.at/tipps/winter/zillertaler-superskipass.html", 1),
    ("2020_2021", "https://web.archive.org/web/20200921030408/https://www.zillertal.at/tipps/winter/zillertaler-superskipass.html", 0),
    ("2021_2022", "https://web.archive.org/web/20220523080143/https://www.zillertal.at/winter/urlaub/zillertaler-superskipass.html", 1),
    ("2022_2023", "https://web.archive.org/web/20230315173810/https://www.zillertal.at/winter/urlaub/zillertaler-superskipass.html", 1),
    ("2023_2024", "https://web.archive.org/web/20240423065510/https://www.zillertal.at/winter/urlaub/zillertaler-superskipass.html", 1),
    ("2024_2025", "https://web.archive.org/web/20241203162655/https://www.zillertal.at/winter/urlaub/zillertaler-superskipass.html", 0),
    ("2025_2026", "https://web.archive.org/web/20251008120100/https://www.zillertal.at/winter/urlaub/zillertaler-superskipass.html", 1),
]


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
  try:
    for _ in range(max_retries):
      with closing(get(url, stream=True, headers=headers, timeout=15)) as resp:
        if is_good_response(resp):
          return resp.content
        time.sleep(1)
    return None
  except RequestException as e:
    print(f"Request error: {e}")
    return None


def scrape_season(season, url, table_idx=1):
  print(f"[{season}] Fetching page...")
  html = simple_get(url)

  if not html:
    print(f"[{season}] Failed to download HTML, skipping.")
    return

  soup = BeautifulSoup(html, "html.parser")
  tables = soup.find_all("table")

  if len(tables) <= table_idx:
    print(f"[{season}] Expected table {table_idx}, but found {len(tables)} table(s). Skipping.")
    return

  t1 = tables[table_idx]
  rows = []

  for tr in t1.find_all("tr"):
    cols = [c.get_text(" ", strip=True) for c in tr.find_all(["th", "td"])]
    if len(cols) >= 4:
      rows.append({
          "days": cols[0],
          "adults_eur": cols[1],
          "teens_eur": cols[2],
          "kids_eur": cols[3],
      })

  df = pd.DataFrame(rows)

  if not df.empty:
    filename = f"zillertal_superskipass_{season}.csv"
    df.to_csv(filename, index=False)
    print(f"[{season}] Saved {len(df)} rows -> {filename}")
  else:
    print(f"[{season}] Table {table_idx} had no valid rows.")


def scrape_all():
  for season, url, table_idx in SEASONS:
    scrape_season(season, url, table_idx)
    time.sleep(1)  # polite pause between Wayback Machine requests


if __name__ == "__main__":
  scrape_all()
