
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
def scrape20122013():
  url = (
    "https://web.archive.org/web/20121127212307/http://www.zillertal.at/de/winter/ski-board/superskipass/preise"
    )
  html = simple_get(url)
  rows=[]
  if html:
    soup = BeautifulSoup(html, "html.parser")
    tables = soup.find_all("table")
    t1=tables[1]
    for r_idx, tr in enumerate(t1.find_all("tr")):
      cols = [c.get_text(" ", strip=True) for c in tr.find_all(["th", "td"])]
      
      
      rows.append({
          "days": cols[0],
          "adults_eur": cols[1],
          "teens_eur": cols[2],
          "kids_eur": cols[3],
      })
    df=pd.DataFrame(rows)
  if not df.empty:
    df.to_csv("zillertal_superskipass_2012_2013.csv", index=False)
  
def scrape2006():
  url = (
    "https://web.archive.org/web/20051214090937/http://www.zillertalski.at/preise_pop.php"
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
    df.to_csv("zillertal_superskipass_2006.csv", index=False)
  

def scrape20132014():
  url = (
      "https://web.archive.org/web/20131128064630/http://www.zillertal.at/de/winter/ski-board/superskipass/preise"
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
    df.to_csv("zillertal_superskipass_20132014.csv", index=False)

def scrape20142015():
  url = (
    "https://web.archive.org/web/20141021075215/http://www.zillertal.at/de/winter/ski-board/superskipass/preise"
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
    df.to_csv("zillertal_superskipass_20142015.csv", index=False)
def scrape20152016():
  url = (
    "https://web.archive.org/web/20160331122746/http://www.zillertal.at/tipps/winter/zillertaler-superskipass.html"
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
    df.to_csv("zillertal_superskipass_20152016.csv", index=False)
def scrape20162017():
  url = (
    "https://web.archive.org/web/20170306170527/https://www.zillertal.at/tipps/winter/zillertaler-superskipass.html"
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
    df.to_csv("zillertal_superskipass_20162017.csv", index=False)

def scrape20172018():
  url = (
    "https://web.archive.org/web/20180512014223/https://www.zillertal.at/tipps/winter/zillertaler-superskipass.html"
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
    df.to_csv("zillertal_superskipass_20172018.csv", index=False)

def scrape20182019():
  url = (
    "https://web.archive.org/web/20190717055653/https://www.zillertal.at/tipps/winter/zillertaler-superskipass.html"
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
    df.to_csv("zillertal_superskipass_20182019.csv", index=False)


def scrape20192020():
  url = (
    "https://web.archive.org/web/20191207161500/https://www.zillertal.at/tipps/winter/zillertaler-superskipass.html"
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
    df.to_csv("zillertal_superskipass_20192020.csv", index=False)

def scrape20202021():
  url = (
    "https://web.archive.org/web/20200921030408/https://www.zillertal.at/tipps/winter/zillertaler-superskipass.html"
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
    df.to_csv("zillertal_superskipass_20202021.csv", index=False)

def scrape20212022():
  url = (
    "https://web.archive.org/web/20220523080143/https://www.zillertal.at/winter/urlaub/zillertaler-superskipass.html"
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
    df.to_csv("zillertal_superskipass_20212022.csv", index=False)

def scraper20222023():
  url = (
    "https://web.archive.org/web/20230315173810/https://www.zillertal.at/winter/urlaub/zillertaler-superskipass.html"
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
    df.to_csv("zillertal_superskipass_20222023.csv", index=False)

def scraper20232024():
  url = (
    "https://web.archive.org/web/20240423065510/https://www.zillertal.at/winter/urlaub/zillertaler-superskipass.html"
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
    df.to_csv("zillertal_superskipass_20232024.csv", index=False)


def scraper20242025():
  url = (
    "https://web.archive.org/web/20241203162655/https://www.zillertal.at/winter/urlaub/zillertaler-superskipass.html"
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
    df.to_csv("zillertal_superskipass_20242025.csv", index=False)

def scraper20252026():
  url = (
    "https://web.archive.org/web/20251008120100/https://www.zillertal.at/winter/urlaub/zillertaler-superskipass.html"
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
    df.to_csv("zillertal_superskipass_20252026.csv", index=False)

def isithtml():
  url = (
      "https://web.archive.org/web/20251008120100/https://www.zillertal.at/winter/urlaub/zillertaler-superskipass.html"
  )
  html = simple_get(url)

  if html:
    soup = BeautifulSoup(html, "html.parser")
    for i, table in enumerate(soup.find_all("table")):
      txt = table.get_text(" ", strip=True)
      print(f"--- Table {i} ---")
      print(txt[:300])
