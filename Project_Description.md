# Project Description: What Drives Zillertal Ski Pass Prices Across Years?

## What the Project Is About
Ski pass prices in the Alps have gone up a lot over the years. Resorts usually explain higher prices with inflation and investments in bigger ski areas, while skiers feel tickets are getting more expensive faster than both.

At first I tried scraping four ski resorts (Zillertal, Solden, Livigno, and Val Thorens), but old website tables across four countries were very different and messy to clean within the 60-hour limit. Because of that, I narrowed the project down to the Zillertal Superskipass in Austria, where I could get a full dataset without missing years from 2012/13 to 2026/27 (plus older snapshots back to 1999/2000) and compare ticket prices with inflation, resort size, and winter tourist numbers.

## Research Question
How much of the multi-year increase in Zillertal adult multi-day ski pass prices (2012/13-2026/27) is explained by general inflation (Austria and Eurozone CPI) and physical resort growth (piste kilometers and lifts), versus extra price increases alongside winter tourist demand?

Sub-questions:
1. Do short passes (3 days), 1-week passes (6 days), and 2-week passes (12 days) grow at the same rate, and how does the price per ski day change from 2 to 21 days?
2. Do yearly ticket hikes follow inflation right away, or with a 1-year delay?
3. Did Zillertal add enough new slope kilometers, lifts, or winter tourists to explain the gap above inflation?

## Data Used
Since old ski pass prices and historical slope counts are not downloadable as CSVs online, I combined four data sources:
1. Zillertal ski pass prices (1999/2000 to 2026/2027): 18 price tables for 1 to 21 day adult passes scraped from old zillertal.at pages on web.archive.org (Wayback Machine) and the current website.
2. Austria and Eurozone CPI inflation: Monthly consumer price index series from FRED, averaged by year so I could compare prices against both local Austrian costs and inflation for Eurozone visitors.
3. Zillertal resort size (2012/13 to 2026/27): Advertised piste kilometers and lift counts scraped from the text of archived zillertal.at pages.
4. Winter tourist demand (2000/01 to 2025/26): Official monthly tourist arrivals and overnight stays scraped from Landesstatistik Tirol HTML tables for Zillertal's four tourism regions, summed over the winter months (November to April).

## Methods and New Techniques Learned
I learned two new techniques outside the normal course modules:
- Automated web scraping with requests and BeautifulSoup on the Wayback Machine (handling changing URLs, adding time.sleep pauses for rate limits, scraping HTML tables, and filtering regex matches by min/max range).
- Interactive plots with Plotly next to my Matplotlib graphs (using buttons to switch between the growth index, nominal euro prices, and real 2026 euro prices, plus an interactive €/day chart across 2 to 21 days).

In Pandas, I cleaned mixed euro strings and half-day rows, skipped 1999/2000 in the euro table because it used old Austrian Schillings, started the resort-growth index in 2013/14 = 100 because Austria changed to GPS slope measurement after 2012/13 (dropping advertised slopes from 671 km to 487 km), used a smooth yearly growth rate from 2013 to 2025 for winter guests because 2020/21 COVID hotel lockdowns ruined normal % change averages, and checked every merge on year with validate="one_to_one".

## Main Findings and Limitations
From 2012/13 to 2026/27, a 6-day adult Zillertal pass rose +85.6% (€215 to €399), while Austrian CPI rose +49.3% (+€78.09 extra in 2026 euros). From 2013/14 onward, average yearly pass growth (4.59% to 5.14%/yr) splits into 2.99%/yr Austrian CPI, +0.89%/yr new piste km (487 to 546 km), and +0.70% to +1.26%/yr above both (close to winter guest arrivals growth of +1.16%/yr). Until 2020/21, ticket prices followed CPI + new piste km very closely, and only pulled ahead after 2021/22, reacting strongly to 2022 inflation one winter later. Main limitations are that lift count (178 to 181) does not capture faster modern gondolas replacing small old chairlifts, and general CPI gives less weight to electricity costs for snowmaking and lifts.
