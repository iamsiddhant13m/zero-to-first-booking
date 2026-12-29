# Zero to First Booking: technical overview

Run on the full Kaggle file `airbnb.csv` (Ashish Jangra, "Airbnb Dataset", CC0). Stack: Python 3, DuckDB (SQL), pandas, scipy, statsmodels. The raw file is not in this repo.

## Order to run
1. `python 02_Pipeline/build_db.py airbnb.csv zfb.duckdb` - load, clean, check
2. `python 03_Funnel_SQL/run_funnel.py zfb.duckdb 03_Funnel_SQL/funnel.sql 06_Dashboard/summary` - eleven SQL queries, saves F1..F11.csv
3. `python 04_Tests/run_tests.py zfb.duckdb 06_Dashboard/summary` - hypothesis tests, saves tests_summary.csv
4. `python 04_Tests/robustness.py zfb.duckdb 06_Dashboard/summary` - robustness checks, saves robustness_summary.csv
5. `python 04_Tests/sample_size.py 06_Dashboard/summary` - A/B sample sizes, saves ab_sizes.csv
6b. `python 04_Tests/age_strata.py zfb.duckdb 06_Dashboard/summary` - gaps inside old and new ID formats and adjusted gaps in points, saves age_strata.csv and adjusted_gaps.csv
6. `python 04_Tests/age_check.py zfb.duckdb 06_Dashboard/summary` - listing-age check (listing ID as a rough age proxy), saves age_by_quintile.csv and age_adjusted.csv
7. `python 04_Tests/photo_check.py zfb.duckdb 06_Dashboard/summary` - photo cap check, saves photo_uncapped.csv
8. `python 04_Tests/price_size_audit.py zfb.duckdb 06_Dashboard/summary` - price and size audit, saves price_size_audit.csv
9. `python 04_Tests/effect_sizes.py zfb.duckdb 06_Dashboard/summary` - gaps in percentage points with 95% ranges, saves effect_sizes.csv
10. `python 04_Tests/power_check.py 06_Dashboard/summary` - simulated power of the A/B test, saves power_simulation.csv
11. `python 04_Tests/make_results_md.py 06_Dashboard/summary RESULTS.md` - writes RESULTS.md from the tables
12. `python 07_Web_Dashboard/build_dashboard.py 06_Dashboard/summary 07_Web_Dashboard/dashboard_template.html out_folder` - writes summary.json and index.html
13. `python 07_Web_Dashboard/check_dashboard.py 06_Dashboard/summary out_folder/index.html` - checks the numbers typed in the page against the tables
Install: `pip install -r requirements.txt` (repo root). No step uses random numbers, so reruns give the same tables.

## Step 1. Load and clean (build_db.py)
- Layer 1 `raw_listings`: the raw CSV, every column as text, untouched. 12,805 rows worldwide.
- Layer 2 `listings_india`, then `listings_clean`. Rules:
  - R1 id kept as text (some ids have 18 digits)
  - R2 country trimmed (raw has " India" with a leading space on most rows)
  - R3 reviews to integer; R4 rating "New" becomes empty
  - R5 price per night (local currency, assumed INR, not confirmed)
  - R6 India only: 2,779 rows
  - R7 place = first part of address; state_raw = second-last part (or first part when the address is "X, India")
  - R8 photos_in_scrape = count of image links (a floor; 1,926 listings show exactly 6)
  - R9 amenity count built but NOT used (scrape caps it near 8)
  - R10 state cleaning: an explicit `STATE_MAP` dictionary (abbreviations, other-script names, city names, typos) turns 77 raw labels into 29 states plus "Unknown" (15 listings)
  - R11 region_type: Hill states = Himachal Pradesh, Uttarakhand, Jammu and Kashmir, Ladakh; everything else Other
  - flags: has_1plus, has_10plus. "No reviews yet" = 0 reviews.
- Checks (the script stops if any fails): 2,779 India rows before and after cleaning; 0 duplicate ids; 0 missing review counts; funnel parts (0, 1, 2-9, 10+) add to 2,779.

## Step 2. SQL funnel (funnel.sql)
- F1 funnel: 2,779 / 2,063 (74.2%) / 989 (35.6%)
- F2 hill vs other: 30.6% vs 22.2% with no reviews
- F3 by state (50+ listings, 11 states)
- F4 price band vs the median of the listing's state group (states under 50 listings pooled as "Other small states"), window function `median(price) OVER (PARTITION BY state_group)`
- F5 guest capacity, F6 photo bands, F7 bedroom bands, F8 type inferred from listing-name words, F9 review mix, F10 gaps (photos, bedrooms), F11 price above 2x vs rest
- Cross-check: an independent pandas count on the raw file gave the same 2,779 / 2,063 / 989.

## Step 3. Hypothesis tests (run_tests.py), all 2,779 listings
- H1 price: chi-square over 5 bands (chi2 34.6, p 5.5e-07, V 0.112); above 2x vs rest 33.9% vs 23.2% (p 5.1e-08); logistic regression with state and guests: odds ratio 1.25 per doubling of price (CI 1.16 to 1.34)
- H2 photos: chi-square (p 2.0e-16, V 0.161); logistic regression with price, guests, state: odds ratio 0.45 for 7+ photos (CI 0.36 to 0.55)
- H3 states: chi-square 117.0, 10 degrees of freedom, p 2.0e-20, V 0.212 (11 states); hill vs other 30.3% vs 23.4% (p 8.2e-05), but without Goa 30.3% vs 29.9% (p 0.88); on all listings without Goa 30.6% vs 27.4% (p 0.098, not significant). These three hill figures use different bases: all listings (F2), the 11 states with 50+ listings, and all listings without Goa
- H5 size: chi-square over 4 bedroom bands (26.4 / 17.5 / 24.0 / 44.5%, p 3.2e-14, V 0.154); logistic regression with state and price ratio: odds ratio 1.99 for 5+ bedrooms (CI 1.50 to 2.65, p 2.2e-06)
- Not tested: amenities (capped in the scrape).
- Not corrected for the number of tests (about 30); all main p-values are far below 0.001, except the hill-without-Goa test, which is reported as not significant.

## Step 4. Robustness (robustness.py)
- A: exactly 6 photos vs 7+ only: 29.6% vs 16.0% with no reviews
- B: pooled odds ratio inside the same state or size (Mantel-Haenszel): photos 0.44 (12 of 12 states agree), price 1.73 (11 of 12), 5+ bedrooms 2.48 (10 of 10)
- C: every state weighted equally: photos 16.6% vs 32.5%, price 36.9% vs 25.3%, 5+ bedrooms 42.9% vs 26.6%
- D: dropping Himachal Pradesh, Goa or Uttarakhand in turn: all three gaps stay
- Host-clustered standard errors were also checked once (2,013 hosts); results unchanged.

## Step 5. A/B sample size (sample_size.py)
Baseline 25.8% with no reviews, target 20.8% (5 points), 0.05 two-sided, power 0.80: 1,119 per group (shown as 1,120); 1,355 per group if two tests share the error budget (0.025 each). Other sizes at 0.05: 3-point 3,206; 4-point 1,776; 6-point 765; 7-point 552.
This is a design only. No experiment was run. The main test in the plan is the Host Experiment Kit (14 days before vs after); the A/B test is the stronger version for a platform with its own data.

## Scope and data notes
- The dashboard is a web page built from the saved tables; the generator and checker are in `07_Web_Dashboard`.
- No real bookings, listing creation dates or scrape date in the data. A review stands in for a completed stay (PROXY).
- Price is assumed to be INR per night.
- The sample is not all of India: Himachal Pradesh, Goa and Uttarakhand are about 55% of listings; Karnataka has only 46.
