# projectforsp - Process Book

1. Starting with collecting data from Zillertal ski resort (02-12-2026) - Learnt how to use web.archive.org and BeautifulSoup to get old tables from websites.
    - Got my first data from zillertal.at and formatted it to take adult prices from 1 to 21 days.
    - Got stuck at first because my script grabbed all tables on the page and crashed with a KeyError on column names.

2. Scraping across the years (04-12-2026) - Learnt how to use enumerate to check table numbers and scrape nested tables (table inside a table).
    - Scraped Zillertal seasons from 1999 to 2027 and also tried Solden on bergfex.
    - Had IndexError on empty rows and scraped the wrong table in a couple years because the prices moved from table 1 to table 0.

3. Automating the scrapers and limiting scope (06-12-2026 / 07-12-2026) - Learnt how to automate scraping with a loop and Wayback API instead of doing every year manually.
    - Built a scraper where I only pass urls, then upgraded it so it finds links automatically (zilertalautomated.py).
    - Wayback blocked me when requests ran too fast so I had to add time.sleep, and the zillertal url changed 3 times over the years.
    - Tried Livigno and Val Thorens too, but Livigno had too many messy tables and Val Thorens missed years, so I stuck to Zillertal.

4. Formatting and joining Zillertal data with Pandas (08-12-2026) - Learnt how to clean strings, change index, flip rows with columns (.T), and join with concat.
    - The 1999/2000 file crashed my script because prices were still in old Austrian Schillings instead of euros, so I skipped it with try/except.
    - Got stuck converting prices to floats because of euro signs in different places, spaces, commas, weird symbols, and 2.5 half-day rows.

5. First visualizations and CPI inflation data (08-12-2026) - Learnt how to turn monthly FRED CPI data into yearly averages, merge tables on year, and make correlation matrices in Matplotlib.
    - Years before 2012 had missing gaps which messed up yearly % change, so I started the main analysis from 2012/13.
    - Rebased prices and CPI to 2012 = 100 so euros and CPI index could fit on the same graph.

6. Final Jupyter Notebook and interactive plots (09-12-2026) - Learnt how to use Plotly for interactive graphs with hover info and buttons.
    - Put the steps and explanations together in final_analysis.ipynb and checked the 1-year inflation delay with .shift(1).
    - Got stuck for a bit on Plotly buttons because euro lines and index lines showed up on top of each other at the same time.

7. Adding Zillertal resort growth and tourism data (10-12-2026) - Learnt how to sum monthly government tables into winter seasons and filter scraped text with regex.
    - Scraped winter tourist arrivals/nights from Tirol statistics and piste km + lift counts from old Zillertal pages, then merged them into zillertal_merged.csv.
    - Hit 404 links at first, and my regex grabbed smaller Mayrhofen/Snow Card numbers until I added a min/max range filter.
    - Piste km dropped from 671 to 487 in 2013 (new GPS measuring rule), so I started the growth index at 2013/14 = 100.

8. Visualizing resort growth vs CPI and ski pass prices (10-12-2026) - Learnt how to break down yearly price increases into CPI, slope growth, and extra increases on stacked bar plots.
    - Plotted resort size and tourist growth first (vizualizationforzillertalgrowth.py), then compared ski pass prices against CPI + piste km together (cpivsskipassandresortgrowth.py and avragesacrosscpiandgrowthchangeprocent.py).
    - Taking a normal mean of yearly % change for winter guests gave a huge fake jump (+12000%) because 2020/21 covid lockdowns were near zero, so I calculated the yearly rate from 2013 to 2025 instead.
    - Tried combining all 4 graphs into one big 2x2 image at first, but it was too crowded so I kept them as separate 2-panel plots.
    - Found that until 2020/21 ski pass prices closely followed CPI + new piste km, and only pulled ahead after 2021/22.

9. Updating the final Jupyter Notebook (11-12-2026) - Updated final_analysis.ipynb to include steps 7 and 8, with minor code adjustments so all datasets and graphs fit together cleanly.
