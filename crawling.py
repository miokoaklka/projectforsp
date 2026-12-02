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


def parse_euro(text):
  if not text:
    return None
  cleaned = text.replace("€", "").replace("\xa0", " ").strip()
  match = re.search(r"\d[\d\s.,]*", cleaned)
  if not match:
    return None
  num_str = match.group(0).replace(" ", "")

  if "," in num_str:
    num_str = num_str.replace(".", "").replace(",", ".")
  try:
    return float(num_str)
  except ValueError:
    return None


def scrape_tariffs(url):
  html = simple_get(url)
  if not html:
    print("Not working.")
    return pd.DataFrame()

  soup = BeautifulSoup(html, "html.parser")
  rows_data = []

  for table in soup.find_all("table"):
    for tr in table.find_all("tr"):
      cols = [c.get_text(" ", strip=True) for c in tr.find_all(["th", "td"])]
      # Oczekujemy co najmniej 4 kolumn: Days, Adults, Teens, Kids
      if len(cols) >= 4:
        days = cols[0]
        adults = parse_euro(cols[1])
        teens = parse_euro(cols[2])
        kids = parse_euro(cols[3])
        if days and adults is not None:
          rows_data.append({
              "days": days,
              "adults_eur": adults,
              "teens_eur": teens,
              "kids_eur": kids,
          })

  return pd.DataFrame(rows_data).drop_duplicates(subset=["days", "adults_eur"])


if __name__ == "__main__":
  url = (
      "https://www.zillertal.at/en/winter/holidays/zillertal-superskipass.html"
  )
  df = scrape_tariffs(url)
  print(df.to_string(index=False))
  if not df.empty:
    df.to_csv("zillertal_superskipass_2026_2027.csv", index=False)
    print(f"\nZapisano {len(df)} wierszy do zillertal_superskipass_2026_2027.csv")
