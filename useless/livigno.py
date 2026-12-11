from contextlib import closing
import re
import time
from bs4 import BeautifulSoup
import pandas as pd
import requests
from requests import RequestException, get

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}

KNOWN_URLS = [
    "https://web.archive.org/web/20010303055432id_/http://www.skipasslivigno.com:80/tariffe1.htm",
    "https://web.archive.org/web/20020216123534id_/http://www.skipasslivigno.com:80/pagineing/tariffeing.htm",
    "https://web.archive.org/web/20070323085040id_/http://www.skipasslivigno.com:80/de/tariffe/livigno0203.php",
    "https://web.archive.org/web/20040504182845id_/http://www.skipasslivigno.com:80/de/tariffe/livigno0304.php",
    "https://web.archive.org/web/20050308202832id_/http://www.skipasslivigno.com:80/en/tariffe/",
    "https://web.archive.org/web/20051206040557id_/http://www.skipasslivigno.com:80/en/tariffe/0506.php",
    "https://web.archive.org/web/20060515201832id_/http://www.skipasslivigno.com/en/tariffe/0607.php",
    "https://web.archive.org/web/20071026033213id_/http://www.skipasslivigno.com:80/en/tariffe/0708.php",
    "https://web.archive.org/web/20080310002456id_/http://www.skipasslivigno.com:80/en/tariffe/0809.php",
    "https://web.archive.org/web/20091031132414id_/http://www.skipasslivigno.com:80/eng/tariffe/tariffe_livigno.php",
    "https://web.archive.org/web/20110107072752id_/http://www.skipasslivigno.com:80/deu/tariffe/tariffe_livigno.php",
    "https://web.archive.org/web/20120318020819id_/http://www.skipasslivigno.com:80/eng/tariffe/",
    "https://web.archive.org/web/20130916111657id_/http://skipasslivigno.com:80/ita/tariffe/",
    "https://web.archive.org/web/20140927224453id_/http://www.skipasslivigno.com:80/en/livigno-rates-2014-15/",
    "https://web.archive.org/web/20150810002200id_/http://www.skipasslivigno.com:80/en/livigno-rates-2015-16/",
    "https://web.archive.org/web/20200928163353id_/https://www.skipasslivigno.com/en/livigno-skipass-rates/",
    "https://web.archive.org/web/20221215115256id_/https://www.skipasslivigno.com/en/livigno-skipass-rates/",
    "https://web.archive.org/web/20240713163727id_/https://www.skipasslivigno.com/en/lifts-rates/",
    "https://www.skipasslivigno.com/en/livigno-skipass-rates/",
]


def is_good_response(resp):
    content_type = resp.headers.get("Content-Type", "").lower()
    return (
        resp.status_code == 200
        and bool(content_type)
        and "html" in content_type
    )


def simple_get(url, max_retries=3):
    for attempt in range(max_retries):
        try:
            with closing(get(url, stream=True, headers=HEADERS, timeout=(10, 45))) as resp:
                if is_good_response(resp):
                    return resp.content
        except RequestException as e:
            print(f"  Attempt {attempt + 1} error for {url}: {e}")
        time.sleep(2 * (attempt + 1))
    return None


def fetch_cdx(cdx_url, max_retries=3):
    for attempt in range(max_retries):
        try:
            resp = requests.get(cdx_url, headers=HEADERS, timeout=(10, 60))
            if resp.status_code == 200:
                return resp.json()[1:]
        except RequestException as e:
            print(f"CDX attempt {attempt + 1} timed out/failed: {e}")
        time.sleep(4 * (attempt + 1))
    return []


def get_season_from_url(url):
    # 1. Explicit range in slug, e.g. '2014-15'
    m1 = re.search(r"(20\d{2})-(\d{2})", url)
    if m1:
        return f"{m1.group(1)}/20{m1.group(2)}"

    # 2. Compact code in old PHP filenames, e.g. '0506.php' or 'livigno0203.php'
    m2 = re.search(r"(?:livigno|/)(\d{2})(\d{2})\.php", url)
    if m2:
        return f"20{m2.group(1)}/20{m2.group(2)}"

    # 3. Wayback Machine timestamp fallback
    match = re.search(r"/web/(\d{4})(\d{2})", url)
    if match:
        year, month = int(match.group(1)), int(match.group(2))
        return f"{year}/{year + 1}" if month >= 8 else f"{year - 1}/{year}"

    # 4. Live current-season URL
    return "2026/2027"


def _lang_priority(url):
    u = url.lower()
    if any(tag in u for tag in ("/en/", "/eng/", "pagineing", "newrates")):
        return 0
    if any(tag in u for tag in ("/de/", "/deu/", "pagineted")):
        return 1
    if any(tag in u for tag in ("/it/", "/ita/", "pagineita")):
        return 2
    return 1


def webarch():
    # Targeted CDX queries (faster and less likely to time out than full-domain '*')
    cdx_queries = [
        (
            "https://web.archive.org/cdx/search/cdx"
            "?url=skipasslivigno.com/en/livigno-skipass-rates/*"
            "&output=json&fl=timestamp,original"
            "&filter=statuscode:200&filter=mimetype:text/html"
            "&collapse=timestamp:4"
        ),
        (
            "https://web.archive.org/cdx/search/cdx"
            "?url=skipasslivigno.com/en/livigno-rates/*"
            "&output=json&fl=timestamp,original"
            "&filter=statuscode:200&filter=mimetype:text/html"
            "&collapse=timestamp:4"
        ),
        (
            "https://web.archive.org/cdx/search/cdx"
            "?url=skipasslivigno.com/en/lifts-rates/*"
            "&output=json&fl=timestamp,original"
            "&filter=statuscode:200&filter=mimetype:text/html"
            "&collapse=timestamp:4"
        ),
    ]

    exclude_kw = (
        "av0", "alta-valtellina", "regional", "lombardia", "rimborsi",
        "sconti", "scuola", "tesspunti", "tpunti", "stmoritz", "baby",
        "p_fam", "s_sabato", "skipass_free", "promo", "aumento",
        "tistruttore", "mar.php", "naturcard", "provinciale", "news",
        "tariffe-bs", "?",
    )

    candidates = list(KNOWN_URLS)
    for cdx in cdx_queries:
        for ts, orig in fetch_cdx(cdx):
            if not any(bad in orig.lower() for bad in exclude_kw):
                candidates.append(f"https://web.archive.org/web/{ts}id_/{orig}")
        time.sleep(1)

    best_by_season = {}
    for url in candidates:
        season = get_season_from_url(url)
        if season not in best_by_season or _lang_priority(url) < _lang_priority(best_by_season[season]):
            best_by_season[season] = url

    return dict(sorted(best_by_season.items()))


def scrape_livigno(url, season):
    html = simple_get(url)
    if not html:
        print(f"Failed to fetch {season}: {url}")
        return pd.DataFrame()

    soup = BeautifulSoup(html, "html.parser")
    markers = (
        "adult", "erwachsene", "adulti",
        "1 day", "1 tag", "1 giorno",
        "6 day", "6 days", "6 tage", "6 giorni",
        "morning", "mattiniero",
    )

    tables = [
        t for t in soup.find_all("table")
        if not t.find("table") and any(m in t.get_text(" ", strip=True).lower() for m in markers)
    ]

    extracted = []
    for idx, table in enumerate(tables):
        rows = []
        for tr in table.find_all("tr"):
            row = []
            for cell in tr.find_all(["th", "td"]):
                txt = cell.get_text(" ", strip=True).replace("*", "")
                span_digits = re.sub(r"\D", "", str(cell.get("colspan", 1)))
                colspan = int(span_digits) if span_digits else 1
                row.extend([txt] * colspan)
            if any(row):
                rows.append(row)

        if len(rows) >= 3:
            df = pd.DataFrame(rows)
            currency = "ITL" if season == "2000/2001" and "€" not in table.get_text() else "EUR"
            df.insert(0, "season", season)
            df.insert(1, "currency", currency)
            df.insert(2, "table_idx", idx)
            df["source_url"] = url
            extracted.append(df)

    return pd.concat(extracted, ignore_index=True) if extracted else pd.DataFrame()


if __name__ == "__main__":
    season_urls = webarch()
    print(f"Found {len(season_urls)} unique seasons:\n")

    all_seasons = []
    for season, url in season_urls.items():
        print(f"[{season}] {url}")
        df = scrape_livigno(url, season)
        if not df.empty:
            fname = f"livigno_{season.replace('/', '')}.csv"
            df.to_csv(fname, index=False)
            all_seasons.append(df)
            print(f"  -> Saved {fname} ({len(df)} rows)")
        else:
            print("  -> No pricing table matched")
        time.sleep(2)

    if all_seasons:
        master_df = pd.concat(all_seasons, ignore_index=True)
        master_df.to_csv("livigno_all_seasons.csv", index=False)
        print(f"\nDone! Combined {len(all_seasons)} seasons into livigno_all_seasons.csv ({len(master_df)} total rows).")
