# Decision log

| ID | Date | Decision | Why |
|---|---|---|---|
| Z-001 | 2026-12-28 | Name: Zero to First Booking | Clear funnel story |
| Z-002 | 2026-12-28 | Repo private until final review | Check licence and README first |
| Z-003 | 2026-12-28 | DuckDB for the pipeline | Free, local, SQL on files |
| Z-004 | 2026-12-28 | Web dashboard built from summary tables | Fits the case-study story (problem, test, plan) and gives one shareable link; numbers come from the saved tables |
| Z-005 | 2026-12-28 | Funnel is a PROXY (reviews = stays) | No public booking data |
| Z-006 | 2026-12-28 | Data: Kaggle "Airbnb Dataset" (CC0), India rows only (replaces AirROI free extracts) | AirROI samples had 100 rows and no zero-review listings; Kaggle has 2,779 Indian listings |
| Z-007 | 2026-12-28 | State cleaning with an explicit STATE_MAP (77 labels to 29 + Unknown) | Raw address parsing left typos, other scripts and cities as "states" |
| Z-008 | 2026-12-28 | Hill states = Himachal Pradesh, Uttarakhand, Jammu and Kashmir, Ladakh | Ladakh appeared after cleaning |
| Z-009 | 2026-12-28 | One base (all 2,779 listings) for every test; states under 50 listings pooled as "Other small states" | Earlier mix of 2,779 and 2,515 gave inconsistent percentages |
| Z-010 | 2026-12-28 | Dropped "hill-only coaching" | Hill gap is mostly Goa; without Goa 3.2 points, p 0.098 |
| Z-011 | 2026-12-28 | Headline says "no review yet", badges say "Pattern found" | Listing age unknown; tests show association, not cause |
| Z-012 | 2026-12-28 | Photo result kept as "directional" and checked 6 vs 7+, within state and size | Photo counts bunch at 6 (likely scrape limit) |
| Z-013 | 2026-12-28 | Added robustness checks (same state, same size, equal state weights, drop one big state) | Sample is skewed to three states |
| Z-014 | 2026-12-28 | Host Experiment Kit is the main test; A/B kept as the platform version | Anyone can run the kit; A/B cannot be run from public data |
| Z-015 | 2026-12-28 | Raw data never on GitHub; aggregate tables only | Dataset terms; privacy |
| Z-016 | 2026-12-28 | Dashboard numbers generated from tables, prose numbers checked by script | Removes hand-typed chart numbers |
| Z-017 | 2026-12-29 | Plan: repo public after final review, live dashboard on GitHub Pages | Licence and README checked; only aggregate tables are in the repo. Live once the update is uploaded |
| Z-018 | 2026-12-29 | MIT licence for the code; dataset stays CC0 from its uploader | Clear reuse terms; the README notes the dataset author's request |
| Z-019 | 2026-12-29 | Tiny p-values described as "far below 0.001" in text; `requirements.txt` and run commands added | Readable results; the project can be rerun from the README alone |
| Z-020 | 2026-12-29 | Outcome renamed "no reviews yet" (was "stalled"); headline asks what differs, not why | The data shows association only, and a new listing also has no reviews |
| Z-021 | 2026-12-29 | Listing ID used as a rough age proxy; Airbnb's "New" tag is not used as age | "New" only means fewer than 3 reviews. The main gaps hold after adjusting for age |
| Z-022 | 2026-12-29 | Photos demoted to "a hint" | 69% of listings show exactly 6 photos (likely a scrape limit) and there is no steady trend among 7+ |
| Z-023 | 2026-12-29 | Kept the 89 listings with 7+ bedrooms; price and size reported with and without them | They look like multi-room homestays priced per room. The patterns hold either way |
| Z-024 | 2026-12-29 | Gaps shown in percentage points with 95% ranges; note that about 30 tests were run without correction | Easier to read than p-values, and honest about repeated testing |
| Z-025 | 2026-12-29 | Action plan, RICE scores, A/B test and Host Experiment Kit labelled as hypotheses; photo RICE confidence cut to 50% | Nothing is tested yet, and the Kit has no control group |
| Z-026 | 2026-12-29 | Extra checks re-run on a database rebuilt from the raw file | An older local database had slightly different state counts. The rebuilt one reproduces every saved table exactly |
| Z-027 | 2026-12-29 | Power of the A/B test checked by simulation (`power_check.py`) | The planned size finds a 5-point drop about 80% of the time, a 3-point drop only about 38% |
| Z-028 | 2026-12-29 | Dashboard recoloured: white background, black and brown charts, dark mode removed | Asked for by the owner; easier to print and screenshot |
| Z-029 | 2026-12-29 | Second review round: age checked inside old and new ID formats (`age_strata.py`), adjusted gaps in points added | The straight-line age term was too crude. Adjusted gaps (price +8, 5+ bedrooms +14) are smaller than the raw ones |
| Z-030 | 2026-12-29 | Added limits: zero reviews is not "never booked", no scrape date, delisted listings missing, bedrooms look defaulted, hosts not clustered | Raised by reviewers; none can be fixed with this file |
| Z-031 | 2026-12-29 | Fixed `requirements.txt` (was missing), test count (about 30), hill-state figure bases | Found by the executor check |
| Z-032 | 2026-12-29 | Added "Start here" walkthrough to the README and seven window-function queries (`interview_queries.sql`) | A visitor should understand the project without asking; the queries use RANK, NTILE, PERCENT_RANK, LAG and running totals on the same data. No new findings |
