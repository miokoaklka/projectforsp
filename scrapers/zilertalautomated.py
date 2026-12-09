from contextlib import closing
import re
import time
from bs4 import BeautifulSoup
import pandas as pd
from requests import RequestException, get

URLS = [
    "zillertal.at/de/winter/ski-board/superskipass/preise",
    "zillertal.at/tipps/winter/zillertaler-superskipass.html",
    "zillertal.at/winter/urlaub/zillertaler-superskipass.html",
]

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}


def get_season_from_url(url):
  match = re.search(r"/web/(\d{4})(\d{2})", url)
  if not match:
    raise ValueError("No Wayback Machine timestamp found in URL.")

  year, month = int(match.group(1)), int(match.group(2))
  if month >= 8:
    return f"{year}/{year + 1}"
  return f"{year - 1}/{year}"


def is_good_response(resp):
  content_type = resp.headers.get("Content-Type", "").lower()
  return (
      resp.status_code == 200
      and bool(content_type)
      and "html" in content_type
  )


def simple_get(url):
  for attempt in range(2):
    try:
      with closing(get(url, stream=True, headers=HEADERS, timeout=20)) as resp:
        time.sleep(6)  # stay safely under Wayback's ~15 req/min limit
        if is_good_response(resp):
          return resp.url, resp.content
        return None, None
    except RequestException as e:
      print(f"  Connection paused ({e}). Waiting 60s for Wayback cooldown...")
      if attempt == 0:
        time.sleep(60)
  return None, None


url_rows = []

for year in range(2013, 2027):  # Feb 2013 = 2012/2013 ... Feb 2026 = 2025/2026
  target_season = f"{year - 1}/{year}"
  found_for_season = False

  for base_url in URLS:
    wayback_request = f"https://web.archive.org/web/{year}0215/{base_url}"
    snap_url, html = simple_get(wayback_request)

    if not html:
      continue

    # Keep February if available, or whatever snapshot Wayback redirected to in the same season
    if get_season_from_url(snap_url) != target_season:
      continue

    print(f"[{target_season}] Found URL: {snap_url}")
    url_rows.append({"season": target_season, "wayback_url": snap_url})

    soup = BeautifulSoup(html, "html.parser")
    tables = soup.find_all("table")
    if tables:
      t1 = next(
          (t for t in tables if "Erwachsene" in t.get_text() or "Tage" in t.get_text()),
          tables[1] if len(tables) > 1 else tables[0],
      )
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
        filename = f"zillertal_superskipass_{target_season.replace('/', '_')}.csv"
        df.to_csv(filename, index=False)
        print(f"[{target_season}] Saved {filename}")

    found_for_season = True
    break

  if not found_for_season:
    print(f"[{target_season}] Missing, skipping.")

url_table = pd.DataFrame(url_rows)
url_table.to_csv("wayback_urls.csv", index=False)
print("\nURL Table:")
print(url_table)
