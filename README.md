# Zero to First Booking

**What differs between Indian Airbnb listings with and without reviews, and what could a host or platform test first?**

**[▶ Live dashboard](https://iamsiddhant13m.github.io/zero-to-first-booking/07_Web_Dashboard/index.html)** · [Findings](#the-answer-in-30-seconds) · [Action plan](#action-plan) · [Technical overview](docs/TECHNICAL_OVERVIEW.md) · [All results](RESULTS.md)

An end-to-end business analytics case study on a public Kaggle file of 2,779 Indian listings: DuckDB pipeline, SQL funnel, Python statistics, product docs, and a three-slide dashboard that ends in a 45-day action plan.

> Independent case study using public data. Not affiliated with or endorsed by Airbnb.

**At a glance**

- **Who:** Siddhant Mishra, applying for entry-level Data Analyst and Business Analyst roles · [GitHub profile](https://github.com/iamsiddhant13m)
- **Tools:** SQL (DuckDB), Python (pandas, statsmodels), an HTML dashboard, Claude (generative AI assistant, used as a pair-analyst; see [AI_LOG.md](AI_LOG.md))
- **One-line finding:** 1 in 4 Indian Airbnb listings in this snapshot has no review yet, and the share is higher for big homes (+20.5 points) and for prices far above the local median (+10.7 points).
- **One-line caution:** one public snapshot, so these are patterns, not causes.

[![Dashboard: problem and analysis](docs/images/dashboard_hero.png)](https://iamsiddhant13m.github.io/zero-to-first-booking/07_Web_Dashboard/index.html)

## Start here: what this project is, in plain English

**The situation.** A host lists a home on Airbnb and waits for the first guest. Many never get a review, which is a sign the first stay may not have happened yet. I asked: *in a public file of Indian listings, what do the listings with no reviews have in common, and what could a host or the platform test first?*

**What I did (4 steps).**
1. **Cleaned the data.** The file has 12,805 listings worldwide. I kept the 2,779 in India, fixed prices, ratings and state names, and checked the counts at every step (`02_Pipeline`).
2. **Counted with SQL.** Eleven queries show the funnel (all listings, 1+ reviews, 10+ reviews) and split it by state, price, size and photos (`03_Funnel_SQL/funnel.sql`). A second file of window-function queries is in `03_Funnel_SQL/interview_queries.sql`.
3. **Tested with Python.** Significance tests and regressions, plus extra checks: same-state comparisons, dropping one state at a time, and a listing-age check (`04_Tests`).
4. **Turned it into a plan.** A three-page dashboard, product documents and a 45-day test plan (`05_Product_Docs`, `07_Web_Dashboard`).

**What I found.** 1 in 4 listings has no review yet. Very large homes (5+ bedrooms) and listings priced far above their state's median are the most likely to have none. Location matters a lot too (Kerala 41.6% vs Goa 9.1%). After adjusting for state, guests and listing age, the gaps are about +8 points for high prices and +14 points for large homes.

**What this does not show.** A review is not the same as a booking, the file is a single snapshot with no dates, and these are patterns, not causes. The plan is a set of ideas to test, not results.

**How to explore (pick one).**
- **30 seconds:** open the [live dashboard](https://iamsiddhant13m.github.io/zero-to-first-booking/07_Web_Dashboard/index.html) and click through its three pages.
- **5 minutes:** read [RESULTS.md](RESULTS.md) for every number and its range.
- **Code:** read `03_Funnel_SQL` and `04_Tests`, or follow the run steps below to rebuild everything from the raw file.
- **Thinking:** [DECISION_LOG.md](DECISION_LOG.md) lists every choice I made and why, and [AI_LOG.md](AI_LOG.md) shows how I used AI and checked it.

**Repo map.**

| Folder or file | What is in it |
|---|---|
| `02_Pipeline` | Builds the database from the raw file |
| `03_Funnel_SQL` | The funnel queries (F1 to F11) and window-function practice queries (Q1 to Q7) |
| `04_Tests` | Statistical tests, robustness and age checks, A/B sizing and power simulation |
| `05_Product_Docs` | Problem statement, metrics, RICE scores, PRD and test plan |
| `06_Dashboard/summary` | Saved summary tables (counts and percentages only, no raw data) |
| `07_Web_Dashboard` | The three-page dashboard and the script that checks its numbers |
| `docs` | Technical overview, data check and images |

## The answer in 30 seconds

1 in 4 listings has no review yet. Big homes and prices far above the local median go with that. Photo count points the same way but only as a hint, and the hill-state gap is mostly Goa.

| What | Number | Label |
|---|---|---|
| Listings with no reviews yet | 25.8% (716 of 2,779) | Derived |
| Priced above 2x the state median vs the rest | 33.9% vs 23.2% with no reviews: **+10.7 points** (range 6.7 to 14.8) | Derived, association |
| 5+ bedroom homes vs the rest | 44.5% vs 24.0% with no reviews: **+20.5 points** (range 14.1 to 27.0) | Derived, association |

More in [RESULTS.md](RESULTS.md): states (Kerala 41.6% to Goa 9.1%), photos, hill states, listing-age check, test sizes. All numbers are counted from one public snapshot.

The price and size gaps hold within the same state, within the same property size, with every state weighted equally, and with any one big state dropped. They also hold after adjusting for listing age (using listing ID as a rough age proxy).

## Dashboard pages

| 1. Problem and analysis | 2. Solution and testing | 3. Action plan |
|---|---|---|
| ![Problem and analysis](docs/images/dashboard_1_problem_and_analysis.png) | ![Solution and testing](docs/images/dashboard_2_solution_and_testing.png) | ![Action plan](docs/images/dashboard_3_action_plan.png) |

The dashboard is one self-contained file, `07_Web_Dashboard/index.html`. It is built from the saved summary tables by `build_dashboard.py`, and `check_dashboard.py` compares every number on the page with those tables.

## Action plan

Four stages over 45 days. Each stage ends with a gate or a decision. The main test is a Host Experiment Kit (14 days before and after one change); an A/B test is the stronger version for a platform with its own data.

![Action plan flowchart](docs/images/action_plan_flowchart.png)

Owners and timing are scenario proposals. The plan, the RICE scores, the A/B test and the Host Experiment Kit are hypotheses to test, not results; the Kit has no control group, so it is a first look only.

**What I would do with real Airbnb data:** use listing creation dates and booking records to measure time to first booking (not reviews), randomise a price guide and a photo prompt on new listings, and start with a two-week pilot in one city.

## Skills demonstrated

| Area | What the project shows |
|---|---|
| **SQL (DuckDB)** | Three-layer pipeline (raw file, `listings_india`, `listings_clean`) with reconciliation checks; eleven funnel queries (F1 to F11) plus seven window-function and CTE queries (`interview_queries.sql`: RANK, NTILE, PERCENT_RANK, LAG, running totals) covering funnel, hill vs other, state, price band, capacity, photos, size, type and review mix |
| **Python** | pandas for cleaning and cross-checks; SciPy and statsmodels for significance tests and logistic regression; robustness checks (within state, within size, equal state weights, drop one state, listing age); A/B sample-size calculation |
| **Analytics thinking** | One clear proxy (a review stands in for a completed stay), every number labelled Observed / Derived / Scenario, a decision log (Z-001 to Z-032) |
| **Product thinking** | Problem statement, metrics, RICE ranking, PRD and test plan in `05_Product_Docs`; a host-level experiment that one host can run alone |
| **Communication** | A three-slide dashboard from problem to test to action plan, with a takeaway under every chart |
| **AI-assisted workflow** | Built with Claude as a pair-analyst under strict rules: no invented numbers, every result run and checked locally. See [AI_LOG.md](AI_LOG.md) |

## How it fits together

```mermaid
flowchart TD
  A["airbnb.csv<br/>12,805 rows"] --> B[("DuckDB raw")]
  B --> C[("listings_india<br/>2,779 rows")]
  C --> D[("listings_clean")]
  D --> E["SQL: 11 funnel queries<br/>+ reconciliation checks"]
  D --> F["Python: tests, robustness,<br/>A/B sizes"]
  E --> G["Summary tables<br/>counts and percentages only"]
  F --> G
  G --> H["Dashboard + RESULTS.md"]
  F --> I["Product docs: PRD,<br/>test plan, 45-day plan"]
```

## Repository map

| Folder or file | Content |
|---|---|
| `02_Pipeline` | `build_db.py`: raw file to clean tables, with reconciliation checks |
| `03_Funnel_SQL` | `funnel.sql` (F1 to F11) and its runner |
| `04_Tests` | hypothesis tests, robustness checks, A/B sizes, `RESULTS.md` generator |
| `05_Product_Docs` | problem, metrics, RICE, PRD, test plan |
| `06_Dashboard/summary` | aggregate result tables (counts and percentages only) |
| `07_Web_Dashboard` | page template, generator, number checker, built `index.html` |
| `docs` | data decision and [technical overview](docs/TECHNICAL_OVERVIEW.md) |
| `RESULTS.md` | all result tables in one place |
| `DECISION_LOG.md` | every definition and decision, with reasons |

## Run it yourself

1. Download `airbnb.csv` from Kaggle ("Airbnb Dataset", Ashish Jangra). The data file is not stored in this repo.
2. Install the packages (Python 3.10 or newer): `pip install -r requirements.txt`
3. Run these from the repo root, in this order:

```bash
python 02_Pipeline/build_db.py airbnb.csv zfb.duckdb
python 03_Funnel_SQL/run_funnel.py zfb.duckdb 03_Funnel_SQL/funnel.sql 06_Dashboard/summary
python 03_Funnel_SQL/run_funnel.py zfb.duckdb 03_Funnel_SQL/interview_queries.sql sql_practice_out   # optional
python 04_Tests/run_tests.py zfb.duckdb 06_Dashboard/summary
python 04_Tests/robustness.py zfb.duckdb 06_Dashboard/summary
python 04_Tests/sample_size.py 06_Dashboard/summary
python 04_Tests/age_check.py zfb.duckdb 06_Dashboard/summary
python 04_Tests/age_strata.py zfb.duckdb 06_Dashboard/summary
python 04_Tests/photo_check.py zfb.duckdb 06_Dashboard/summary
python 04_Tests/price_size_audit.py zfb.duckdb 06_Dashboard/summary
python 04_Tests/effect_sizes.py zfb.duckdb 06_Dashboard/summary
python 04_Tests/power_check.py 06_Dashboard/summary
python 04_Tests/make_results_md.py 06_Dashboard/summary RESULTS.md
python 07_Web_Dashboard/build_dashboard.py 06_Dashboard/summary 07_Web_Dashboard/dashboard_template.html dashboard_out
python 07_Web_Dashboard/check_dashboard.py 06_Dashboard/summary dashboard_out/index.html
```

No step uses random numbers, so the same file gives the same tables every time. What each step does is in [docs/TECHNICAL_OVERVIEW.md](docs/TECHNICAL_OVERVIEW.md).

## Read with care

- "No reviews yet" means 0 reviews. A review stands in for a completed stay. Listing dates are not in the file, so I used the listing ID as a rough age check (`04_Tests/age_check.py`). Newer listings are much more likely to have no reviews (11.2% of the oldest fifth vs 50.0% of the newest). The photo, bedroom and price patterns point the same way inside old and new listings (`04_Tests/age_strata.py`), but the age control is rough: with it, the price gap is about +8 points and the 5+ bedroom gap about +14, smaller than the raw +10.7 and +20.5. Airbnb's "New" tag only means fewer than 3 reviews, so it is not an age signal.
- The patterns are associations, not proof of cause.
- Zero reviews cannot tell "never booked" from "booked but not reviewed". The file has no scrape date, and delisted listings are missing, so 25.8% describes this file, not all of India.
- Bedrooms look partly defaulted (51% of listings show exactly 1), and only 245 listings have 5+ bedrooms. The state names were cleaned by hand from addresses. Confidence ranges ignore that one host can own several listings.
- About 30 tests and checks were run with no correction for repeated testing. The main gaps are far below even a strict cut-off (p under 0.002); the hill-state gap without Goa is not (p = 0.098).
- The price gap only shows above 2x the state median; between 0.5x and 2x the no-review share is flat (20% to 26%).
- One scrape, not a census of India: Himachal Pradesh, Goa and Uttarakhand make up about 55% of the listings.
- Photo counts come from image links and bunch at exactly 6, so the photo result is directional.
- The A/B test is a design. A simulation (`04_Tests/power_check.py`) shows the planned size finds a real 5-point drop about 80% of the time, but a 3-point drop only about 38% of the time.
- The Host Experiment Kit is the first step a host can run on their own.

## Data and licence

Code is released under the [MIT licence](LICENSE). The dataset is licensed CC0 by its uploader; its author asks users to follow Airbnb's terms. Only aggregate tables (counts and percentages) are included here.

Author: Siddhant Mishra · [GitHub](https://github.com/iamsiddhant13m)
