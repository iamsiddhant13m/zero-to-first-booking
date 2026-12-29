# Zero to First Booking

**Why do Indian Airbnb listings stall before a first review, and what should a host or platform try first?**

**[▶ Live dashboard](https://iamsiddhant13m.github.io/zero-to-first-booking/07_Web_Dashboard/index.html)** · [Findings](#the-answer-in-30-seconds) · [Action plan](#action-plan) · [Technical overview](docs/TECHNICAL_OVERVIEW.md) · [All results](RESULTS.md)

An end-to-end business analytics case study on a public Kaggle file of 2,779 Indian listings: DuckDB pipeline, SQL funnel, Python statistics, product docs, and a three-slide dashboard that ends in a 45-day action plan.

> Independent case study using public data. Not affiliated with or endorsed by Airbnb.

[![Dashboard: problem and analysis](docs/images/dashboard_hero.png)](https://iamsiddhant13m.github.io/zero-to-first-booking/07_Web_Dashboard/index.html)

## The answer in 30 seconds

1 in 4 listings has no review yet. Photos, price against the local median and property size go with who stalls. State matters too, but the hill-state gap is mostly Goa.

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
| A/B test size for a 5-point drop | about 1,100 listings per group | Scenario, designed |
| Target in the plan | stalled share 25.8% to 20.8% | Scenario |

The three main patterns hold within the same state, within the same property size, with every state weighted equally, and with any one big state dropped.

## Dashboard pages

| 1. Problem and analysis | 2. Solution and testing | 3. Action plan |
|---|---|---|
| ![Problem and analysis](docs/images/dashboard_1_problem_and_analysis.png) | ![Solution and testing](docs/images/dashboard_2_solution_and_testing.png) | ![Action plan](docs/images/dashboard_3_action_plan.png) |

The dashboard is one self-contained file, `07_Web_Dashboard/index.html`. It is built from the saved summary tables by `build_dashboard.py`, and `check_dashboard.py` compares every number on the page with those tables.

## Action plan

Four stages over 45 days. Each stage ends with a gate or a decision. The main test is a Host Experiment Kit (14 days before and after one change); an A/B test is the stronger version for a platform with its own data.

![Action plan flowchart](docs/images/action_plan_flowchart.png)

Owners and timing are scenario proposals.

## Skills demonstrated

| Area | What the project shows |
|---|---|
| **SQL (DuckDB)** | Three-layer pipeline (raw file, `listings_india`, `listings_clean`) with reconciliation checks; eleven funnel queries (F1 to F11) covering funnel, hill vs other, state, price band, capacity, photos, size, type and review mix |
| **Python** | pandas for cleaning and cross-checks; SciPy and statsmodels for chi-square, Cramér's V, logistic regression and Mantel-Haenszel; robustness checks (within state, within size, equal state weights, drop one state); A/B sample-size calculation |
| **Analytics thinking** | One clear proxy (a review stands in for a completed stay), every number labelled Observed / Derived / Scenario, a decision log (Z-001 to Z-016) |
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
python 04_Tests/run_tests.py zfb.duckdb 06_Dashboard/summary
python 04_Tests/robustness.py zfb.duckdb 06_Dashboard/summary
python 04_Tests/sample_size.py 06_Dashboard/summary
python 04_Tests/make_results_md.py 06_Dashboard/summary RESULTS.md
python 07_Web_Dashboard/build_dashboard.py 06_Dashboard/summary 07_Web_Dashboard/dashboard_template.html dashboard_out
python 07_Web_Dashboard/check_dashboard.py 06_Dashboard/summary dashboard_out/index.html
```

No step uses random numbers, so the same file gives the same tables every time. What each step does is in [docs/TECHNICAL_OVERVIEW.md](docs/TECHNICAL_OVERVIEW.md).

## Read with care

- "Stalled" means 0 reviews. A review stands in for a completed stay, and listing age is not in the file, so some stalled listings may simply be new.
- The patterns are associations, not proof of cause.
- One scrape, not a census of India: Himachal Pradesh, Goa and Uttarakhand make up about 55% of the listings.
- Photo counts come from image links and bunch at exactly 6, so the photo result is directional.
- The A/B test is a design. The Host Experiment Kit is the first step a host can run on their own.

## Data and licence

Code is released under the [MIT licence](LICENSE). The dataset is licensed CC0 by its uploader; its author asks users to follow Airbnb's terms. Only aggregate tables (counts and percentages) are included here.

Author: Siddhant Mishra · [GitHub](https://github.com/iamsiddhant13m)