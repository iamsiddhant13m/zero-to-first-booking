# Decision log

| ID | Date | Decision | Why |
|---|---|---|---|
| Z-001 | 2026-12-28 | Name: Zero to First Booking | Clear funnel story |
| Z-002 | 2026-12-28 | Repo private until final review | Check licence and README first |
| Z-003 | 2026-12-28 | DuckDB for the pipeline | Free, local, SQL on files |
| Z-004 | 2026-12-28 | Web dashboard from summary tables (replaces "Power BI from summary tables") | Case-study story and one shareable link; a .pbix would embed data. Power BI is shown in the Olist project |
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
