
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


def scraper20232024():
  url = (
    "https://web.archive.org/web/20240205074301/https://www.bergfex.com/soelden/preise/"
    )
  html = simple_get(url)
  rows=[]
  if html:
    soup = BeautifulSoup(html, "html.parser")
    tables = soup.find_all("table")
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
    df.to_csv("soldenmainsesonskipass_20232024.csv", index=False)

def scraper20222023():
  url = (
    "https://web.archive.org/web/20221208130228/https://www.bergfex.com/soelden/preise/"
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
    
    df=pd.DataFrame(rows)
  if not df.empty:
    df.to_csv("soldenmainsesonskipass_20222023.csv", index=False)

def scraper20172018():
  url = (
    "https://web.archive.org/web/20221208130228/https://www.bergfex.com/soelden/preise/"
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
    
    df=pd.DataFrame(rows)
  if not df.empty:
    df.to_csv("soldenmainsesonskipass_20172018.csv", index=False)

def scraper20142015():
  url = (
    "https://web.archive.org/web/20150320154723/https://www.bergfex.com/soelden/preise/"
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
    
    df=pd.DataFrame(rows)
  if not df.empty:
    df.to_csv("soldenmainsesonskipass_20142015.csv", index=False)


def scraper20132014():#table inside a table 
    url = "https://web.archive.org/web/20131211005227id_/https://www.bergfex.com/soelden/preise/"
    html = simple_get(url)
    if not html:
        raise RuntimeError("Failed to retrieve HTML from Wayback Machine.")

    soup = BeautifulSoup(html, "html.parser")

    wrapper = next(
        t for t in soup.find_all("table")
        if "1 Day" in t.get_text() and "Adults" in t.get_text()
    )

    sub_tables = wrapper.find_all("table")
    sub_dfs = []

    for i, sub in enumerate(sub_tables):
        cells = [
            c.get_text(" ", strip=True)
            for c in sub.find_all(["th", "td"])
            if c.get_text(strip=True)
        ]
        df_sub = pd.DataFrame([cells])
        sub_dfs.append(df_sub)
       
    # 1. Stack the 4 price rows on top of each other and reset the row index
    df = pd.concat(sub_dfs[1:], ignore_index=True)

    # 2. Apply the day labels from sub_dfs[0] as column names
    df.columns = ["category"] + sub_dfs[0].iloc[0].tolist()
    df = df.set_index("category").T.reset_index(names="days")
    df.columns.name = None
    
    
    if not df.empty:
        df.to_csv("soldenmainsesonskipass_20132014.csv", index=False)
    



    return df

def scraper_20112012():
    url = "https://web.archive.org/web/20120321083604id_/https://www.bergfex.com/soelden/preise/"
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

    df.to_csv("soldenmainsesonskipass_20112012.csv", index=False)
    return df



def scraper_20112012():
    url = "https://web.archive.org/web/20120321083604id_/https://www.bergfex.com/soelden/preise/"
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

    df.to_csv("soldenmainsesonskipass_20112012.csv", index=False)
    return df




def isithtml():
  url = (
      "https://web.archive.org/web/20120318233010/http://www.bergfex.com/soelden/preise"
      )
  html = simple_get(url)

  if html:
    soup = BeautifulSoup(html, "html.parser")
    for i, table in enumerate(soup.find_all("table")):
      txt = table.get_text(" ", strip=True)
      print(f"--- Table {i} ---")
      print(txt[:400])
isithtml()