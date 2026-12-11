from contextlib import closing
import re
import time
from bs4 import BeautifulSoup
import pandas as pd
from requests import RequestException, get
from io import StringIO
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
    return 
  

  

def scrape(url,season):
    
    html = simple_get(url)

    if not html:
        raise RuntimeError("Failed to retrieve HTML from Wayback Machine.")

    soup = BeautifulSoup(html, "html.parser")

    # 1. Grab the first pricing wrapper table (Table 1)
    wrapper = next(
        t for t in soup.find_all("table")
        if "1 Day" in t.get_text() and "Erwachsene" in t.get_text()
    )

    # 2. Extract the 5 nested sub-tables (Table 2 through Table 6)
    sub_tables = wrapper.find_all("table")
    sub_dfs = []
    for sub in sub_tables:
        cells = [
            c.get_text(" ", strip=True)
            for c in sub.find_all(["th", "td"])
            if c.get_text(strip=True)
        ]
        sub_dfs.append(pd.DataFrame([cells]))

    # 3. Stack price rows, apply day headers, and transpose so days are rows
    df = pd.concat(sub_dfs[1:], ignore_index=True)
    df.columns = ["category"] + sub_dfs[0].iloc[0].tolist()

    df = df.set_index("category").T.reset_index(names="days")
    df.columns.name = None

    # Optional: rename German columns to match your 2013 CSV
    df = df.rename(columns={
        "Erwachsene": "adults_eur",
        "Kinder": "kids_eur",
        "Jugend": "teens_eur",
        "Senioren": "seniors_eur",
    })

    df.to_csv(f"valthorens_{season.replace('/', '')}.csv", index=False)

    

def isithtml(url):
  
  html = simple_get(url)

  if html:
    soup = BeautifulSoup(html, "html.parser")
    for i, table in enumerate(soup.find_all("table")):
      txt = table.get_text(" ", strip=True)
      print(f"--- Table {i} ---")
      print(txt[:400])

def scraperforsingletable(url,season):
  
  html = simple_get(url)
  rows=[]
  if html:
    soup = BeautifulSoup(html, "html.parser")
    tables = soup.find_all("table")
    t1=tables[0]
    sub_tables = t1.find_all("table")
    if len(sub_tables) > 0:
        return scrape(url, season)
    t1=tables[0]
    for r_idx, tr in enumerate(t1.find_all("tr")):
      cols = [c.get_text(" ", strip=True) for c in tr.find_all(["th", "td"])]
      
      if len(cols)>2:
        rows.append({
            "days": cols[0],
            "adults_eur": cols[1],
            "teens_eur": cols[2],
            "kids_eur": cols[3],
        })
    
    df=pd.DataFrame(rows)
  if not df.empty:
    df.to_csv(f"valthorens_{season.replace('/', '')}.csv", index=False)






def get_season_from_url(url):
    match = re.search(r"/web/(\d{4})(\d{2})", url)
    if not match:
        raise ValueError("No Wayback Machine timestamp found in URL.")

    year, month = int(match.group(1)), int(match.group(2))
    if month >= 8:
        return f"{year}/{year + 1}"
    return f"{year - 1}/{year}"
urls=["https://web.archive.org/web/20220125041717/https://www.bergfex.at/val-thorens/preise/","https://web.archive.org/web/20161227150329/http://www.bergfex.at/val-thorens/preise/",
      ]


for url in urls:
    scraperforsingletable(url,get_season_from_url(url))