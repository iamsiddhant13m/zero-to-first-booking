# Download test (Hyderabad, 28 Dec 2026)

Free web download tried in CSV and Parquet. Files stay on the laptop, not in this repo.

- Page says 2,876 active listings. Each download has 100 rows, 80 columns (a sample).
- Parquet sample: num_reviews min is 1. No zero-review listings, so the stalled step cannot be tested.
- No city/state/country column in the download.
- ttm_avg_rate never null in the sample: it favours booked listings.
- No listing created-date or first-review-date column.
- CSV had about 9 malformed rows.

Conclusion: the free download cannot support the funnel. Need another source or route before Phase 2.
