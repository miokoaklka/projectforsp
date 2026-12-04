#wayback machine puts older sites into img.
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








  
if __name__ == "__main__":
  url = (
      "https://web.archive.org/web/20021012114454/http://www.zillertalski.at/content.php?modul=skigebiete&nav=superskipass&img=superskipass"
  )
  html = simple_get(url)
  rows=[]
  if html:
    soup = BeautifulSoup(html, "html.parser")
    print("Tables:", len(soup.find_all("table")))
    imgs = [img.get("src") for img in soup.find_all("img")]
    print("Images:", imgs[:15])
    tables = soup.find_all("table")
    t7 = tables[7]
    #enumerate gives index - whats inside this index
    for r_idx, tr in enumerate(t7.find_all("tr")):
      cols = [c.get_text(" ", strip=True) for c in tr.find_all(["th", "td"])]
      
      rows.append({
          "days": cols[0],
          "adults_eur": cols[1],
          "teens_eur": cols[3],
          "kids_eur": cols[5],
      })
  df=pd.DataFrame(rows)
  if not df.empty:
    df.to_csv("zillertal_superskipass_2002_2003.csv", index=False)



  
  