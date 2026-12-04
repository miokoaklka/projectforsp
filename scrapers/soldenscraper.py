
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
    return 
  
def scraper20262027():
  url = (
    "https://www.soelden.com/en/activities/winter/skiing-snowboarding/skipasses-prices/winter#tab:Main-season"
    )
  html = simple_get(url)
  rows=[]
  if html:
    soup = BeautifulSoup(html, "html.parser")
    tables = soup.find_all("table")
    t1=tables[1]
    for r_idx, tr in enumerate(t1.find_all("tr")):
      cols = [c.get_text(" ", strip=True) for c in tr.find_all(["th", "td"])]
      
      if len(cols)>2:
        rows.append({
            "days": cols[0],
            "adults_eur": cols[1],
            "teens_eur": cols[2],
            "kids_eur": cols[3],
        })
    if html:
        soup = BeautifulSoup(html, "html.parser")
        tables = soup.find_all("table")
        t1=tables[2]
        for r_idx, tr in enumerate(t1.find_all("tr")):
            if r_idx==0:
              continue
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
    df.to_csv("soldenmainsesonskipass_20262027.csv", index=False)

def scraper20252026():
  url = (
    "https://web.archive.org/web/20250214040740/https://www.soelden.com/en/activities/winter/skiing-snowboarding/skipasses-prices/winter#tab:Main-season#tab:Main-season"
    )
  html = simple_get(url)
  rows=[]
  if html:
    soup = BeautifulSoup(html, "html.parser")
    tables = soup.find_all("table")
    t1=tables[2]
    for r_idx, tr in enumerate(t1.find_all("tr")):
      cols = [c.get_text(" ", strip=True) for c in tr.find_all(["th", "td"])]
      
      if len(cols)>2:
        rows.append({
            "days": cols[0],
            "adults_eur": cols[1],
            "teens_eur": cols[2],
            "kids_eur": cols[3],
        })
    if html:
        soup = BeautifulSoup(html, "html.parser")
        tables = soup.find_all("table")
        t1=tables[3]
        for r_idx, tr in enumerate(t1.find_all("tr")):
            if r_idx==0:
              continue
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
    df.to_csv("soldenmainsesonskipass_20252026.csv", index=False)

def isithtml():
  url = (
      "https://www.soelden.com/en/activities/winter/skiing-snowboarding/skipasses-prices/winter#tab:Main-season"
      )
  html = simple_get(url)

  if html:
    soup = BeautifulSoup(html, "html.parser")
    for i, table in enumerate(soup.find_all("table")):
      txt = table.get_text(" ", strip=True)
      print(f"--- Table {i} ---")
      print(txt[:400])
scraper20252026()