# Zero to First Booking

**Marketplace supply activation: Airbnb India case study.** Why do Indian Airbnb listings stall before a first review, and what should a host or platform try? SQL, Python and DuckDB for the analysis; a three-slide web dashboard for the story (problem and analysis, solution and testing, action plan).

Independent case study using a public Kaggle file. Not Airbnb work, and not endorsed by Airbnb.

## Headline findings (2,779 Indian listings, one snapshot)
- 25.8% of listings have no review yet; 35.6% have 10 or more.
- Patterns (associations, not proof of cause): 7+ photos 16.0% stalled vs 30.0%; price above 2x the state median 33.9% vs 23.2%; 5+ bedroom homes 44.5% vs 24.0%.
- States differ a lot (Kerala 42% to Goa 9%). The hill-state gap is mostly Goa: without Goa it is 3.2 points and not significant.
- The three main patterns hold within the same state, within the same size, with every state weighted equally, and with any one big state dropped.
- Plan: a 45-day action plan; a Host Experiment Kit (14 days before vs after one change) as the main test; an A/B test as the stronger version (designed, not run).

Full tables: [RESULTS.md](RESULTS.md). How it was done: [docs/TECHNICAL_OVERVIEW.md](docs/TECHNICAL_OVERVIEW.md). Product write-up: [05_Product_Docs/PRODUCT_DOCS.md](05_Product_Docs/PRODUCT_DOCS.md).

## Data notes (read these first)
- "Stalled" = 0 reviews. A review is a PROXY for a completed stay. Listing age and creation date are not in the file, so some stalled listings may be new.
- One scrape, date not stated (file dated 2024). Not a census of India: Himachal Pradesh, Goa and Uttarakhand are about 55% of the listings; Karnataka has only 46.
- Photo counts come from image links in the scrape and bunch at exactly 6, so the photo result is directional.
- Price is assumed to be INR per night. Amenities are capped near 8 and are not used.
- Not computable from this data: season, calendar, events, real bookings. The plan says how to record them.
- The dataset is licensed CC0 by its uploader; its author asks users to follow Airbnb's terms. **The raw file is not in this repo.** Only aggregate tables are.

## Folders
| Folder | What |
|---|---|
| `00_Blueprint` | Early plan (some choices changed; see DECISION_LOG) |
| `02_Pipeline` | `build_db.py`: raw to clean, with reconciliation checks |
| `03_Funnel_SQL` | `funnel.sql` (F1 to F11) and its runner |
| `04_Tests` | hypothesis tests, robustness checks, A/B sizes, RESULTS.md generator |
| `05_Product_Docs` | problem, metrics, RICE, PRD, test plan |
| `06_Dashboard/summary` | aggregate result tables (counts and percentages only) |
| `07_Web_Dashboard` | page template, generator, number checker, built `index.html` |

## Run it
Get `airbnb.csv` from Kaggle ("Airbnb Dataset", Ashish Jangra), then follow the order in [docs/TECHNICAL_OVERVIEW.md](docs/TECHNICAL_OVERVIEW.md). Needs `duckdb pandas scipy statsmodels pyarrow`.

## Why a web dashboard and not Power BI
This is a product case study that moves from problem to test to action plan, from a one-time snapshot with no refresh. A web page tells that story in one link anyone can open, and its numbers come from the saved tables (checked by `check_dashboard.py`). There is no `.pbix` in this project. Power BI is used in the Olist project.

## Limits of the A/B plan
Designed, not run. Public data cannot show that a change works. The Host Experiment Kit gives a signal for one host; a platform with its own data can confirm with a randomised test (about 1,100 listings per group for a 5-point drop).
