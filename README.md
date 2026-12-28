# Zero to First Booking

**Why do Indian Airbnb listings stall before a first review, and what should a host or platform try first?**
An end-to-end business analytics case study on a public Kaggle file of 2,779 Indian listings: DuckDB pipeline, SQL funnel, Python statistics, product docs, and a three-slide web dashboard that ends in a 45-day action plan.

> Independent case study using public data. Not Airbnb work, and not endorsed by Airbnb.

**Dashboard:** open `07_Web_Dashboard/index.html` in any browser. It is one self-contained file and needs no internet.

![Dashboard: problem and analysis](docs/images/dashboard_hero.png)

## The answer in 30 seconds

1 in 4 listings has no review yet. Photos, price against the local median, and property size go with who stalls; state matters, but the hill-state gap is mostly Goa.

| Finding | Number | Label |
|---|---|---|
| Listings analysed | 2,779 (Indian rows of 12,805 worldwide) | Observed |
| Stalled (0 reviews) | 25.8% (716 listings) | Derived |
| Have 1+ review / 10+ reviews | 74.2% (2,063) / 35.6% (989) | Derived |
| Photos: 7+ vs fewer than 7, share stalled | 16.0% vs 30.0% | Derived, association |
| Price above 2x the state median vs the rest | 33.9% vs 23.2% stalled | Derived, association |
| 5+ bedroom homes vs the rest | 44.5% (245 listings) vs 24.0% stalled | Derived, association |
| Hill states vs other states | 30.6% vs 22.2% stalled; without Goa 30.6% vs 27.4% (p = 0.098, not significant) | Derived |
| Range across states (50+ listings) | Kerala 41.6% down to Goa 9.1% | Derived |
| A/B test size for a 5-point drop | about 1,100 listings per group | Scenario, designed not run |
| Target in the plan | stalled share 25.8% to 20.8% | Scenario |

The three main patterns hold within the same state, within the same size, with every state weighted equally, and with any one big state dropped.

Not computable from this data: season, calendar, real bookings, listing age, causes. The project says so openly instead of guessing.

## Dashboard pages

| 1. Problem and analysis | 2. Solution and testing | 3. Action plan |
|---|---|---|
| ![p1](docs/images/dashboard_1_problem_and_analysis.png) | ![p2](docs/images/dashboard_2_solution_and_testing.png) | ![p3](docs/images/dashboard_3_action_plan.png) |

`07_Web_Dashboard/index.html` is built from the saved summary tables by `build_dashboard.py`, and `check_dashboard.py` compares every number on the page with those tables.

## Action plan

Four stages over 45 days. Each stage ends with a gate or a decision. The main test is a Host Experiment Kit (14 days before and after one change); an A/B test is the stronger platform version.

![Action plan flowchart](docs/images/action_plan_flowchart.png)

Owners and timing are Scenario proposals. Host tests give a signal for one host, not proof.

## Skills demonstrated

| Area | What the project shows |
|---|---|
| **SQL (DuckDB)** | Three-layer pipeline (raw file, `listings_india`, `listings_clean`) with reconciliation checks; eleven funnel queries (F1 to F11) covering funnel, hill vs other, state, price band, capacity, photos, size, type and review mix |
| **Python** | pandas for cleaning and cross-checks; SciPy and statsmodels for chi-square, Cramer's V, logistic regression and Mantel-Haenszel; robustness checks (within state, within size, equal state weights, drop one state); A/B sample-size calculation |
| **Analytics thinking** | One clear proxy (a review stands in for a completed stay), every number labelled Observed / Derived / Scenario / Not computable, a decision log (Z-001 to Z-016), limits stated up front |
| **Product thinking** | Problem statement, metrics, RICE ranking, PRD and test plan in `05_Product_Docs`; a host-level experiment that a host can run alone |
| **Communication** | A three-slide dashboard from problem to test to action plan, with a takeaway under every chart |
| **AI-assisted workflow** | Built with Claude as a pair-analyst under strict rules: no invented numbers, every result run and checked locally. See [AI_LOG.md](AI_LOG.md) |

## How it fits together

```mermaid
flowchart LR
  A[airbnb.csv: 12,805 rows] --> B[(DuckDB raw)]
  B --> C[(listings_india: 2,779)]
  C --> D[(listings_clean)]
  D --> E[11 SQL queries F1 to F11 + reconciliation checks]
  D --> F[Python: tests, robustness, A/B sizes]
  E --> G[Summary tables: counts and percentages only]
  F --> G
  G --> H[Web dashboard + RESULTS.md]
  F --> I[Product docs: PRD, test plan, 45-day plan]
```

## Repository map

| Folder or file | Content |
|---|---|
| `00_Blueprint` | early plan (some choices changed; see the decision log) |
| `02_Pipeline` | `build_db.py`: raw to clean, with reconciliation checks |
| `03_Funnel_SQL` | `funnel.sql` (F1 to F11) and its runner |
| `04_Tests` | hypothesis tests, robustness checks, A/B sizes, `RESULTS.md` generator |
| `05_Product_Docs` | problem, metrics, RICE, PRD, test plan |
| `06_Dashboard/summary` | aggregate result tables (counts and percentages only) |
| `07_Web_Dashboard` | page template, generator, number checker, built `index.html` |
| `docs` | data checks, schema notes, [technical overview](docs/TECHNICAL_OVERVIEW.md) |
| `RESULTS.md` | all result tables in one place |
| `DECISION_LOG.md` | every definition and decision, with reasons |

## Run it yourself

1. Download `airbnb.csv` from Kaggle ("Airbnb Dataset", Ashish Jangra). The data is not in this repo.
2. `pip install duckdb pandas scipy statsmodels pyarrow`
3. Follow the run order in [docs/TECHNICAL_OVERVIEW.md](docs/TECHNICAL_OVERVIEW.md).

## Why a web dashboard and not Power BI

This is a product case study that moves from problem to test to action plan, built on a one-time snapshot with no refresh. A web page tells that story in one file anyone can open, and its numbers come from the saved tables. There is no `.pbix` in this project. Power BI is used in the [Olist project](https://github.com/iamsiddhant13m/Marketplace-Operations-Intelligence).

## Limits

- "Stalled" means 0 reviews. A review is a proxy for a completed stay, and the file has no listing age, so some stalled listings may simply be new.
- Patterns are associations, not proof of cause.
- One scrape, date not stated. Not a census of India: Himachal Pradesh, Goa and Uttarakhand are about 55% of the listings; Karnataka has only 46.
- Photo counts come from image links in the scrape and bunch at exactly 6, so the photo result is directional.
- Price is assumed to be INR per night. Amenities are capped near 8 and are not used.
- The A/B test is designed, not run. Public data cannot show that a change works.
- Scenario numbers are plans and targets, not forecasts.

## Data and licence

The dataset is licensed CC0 by its uploader; its author asks users to follow Airbnb's terms. **The raw file is not in this repo.** Only aggregate tables are.

Author: Siddhant Mishra · [GitHub](https://github.com/iamsiddhant13m)
