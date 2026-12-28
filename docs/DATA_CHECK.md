# Data check (Phase 0)

Status: first pass, 28 Dec 2026. Every line below was read from AirROI's public pages. Nothing has been downloaded yet.

## Source
- AirROI Data Portal (https://www.airroi.com/data-portal), listing-level extracts per market, refreshed monthly.
- Formats: CSV, JSON, Parquet. Free to download, per the market page.
- Licence on the Hyderabad page: **CC BY-NC 4.0** (non-commercial and academic; commercial licences by request).
- Citation (APA) pattern from the page: AirROI. (2026). Hyderabad, India Airbnb Dataset [Data set, snapshot November 30, 2026].

## What the Hyderabad page lists (Observed)
- Listings table: 2,876 active listings, snapshot 30 Nov 2026. Key columns: listing_id, room_type, latitude, longitude, bedrooms, host_id, professional_management, registration, registration_details, ttm_revenue, ttm_occupancy, ttm_avg_rate, +71 more (schema link on page).
- Reviews table: listing_id, review_id, review_date, rating, reviewer_country.
- Calendar tables (past and future 12 months): listing_id, date, vacant_days, reserved_days, occupancy, revenue, rate_avg, booked_rate_avg, +6 more.
- Host table: marked "Coming soon".

## Other Indian markets seen in search results (counts as shown there)
- Gurugram 2,135 (Oct 2026), New Delhi 2,947 (Oct 2026), Bengaluru 6,476, Mapusa 5,178, Delhi 3,691.
- Hill markets seen: Dehradun 1,041 (Oct 2026), Lansdowne 19, Bhateliya.
- Page for Dehradun at the www dataset URL returned 404 on 28 Dec 2026. Re-check the exact link before relying on it.

## Not yet confirmed (do in Phase 0, by you)
1. Open the full schema and confirm: is there a photo count, amenity count, price, review count, listing created date or first-review date?
2. Do a Dehradun / Manali / Shimla / Mussoorie check: does a dataset page exist and how many listings?
3. Confirm the download button works without a paid plan. Do NOT scrape.

## Licence rules for this repo
- Raw files stay on your laptop only (see .gitignore). Never commit data.
- Dashboards use summary tables only, no listing-level rows.
- Cite AirROI in README. Keep the project non-commercial (CC BY-NC).
- This is an independent case study, not Airbnb work. Funnel steps are a PROXY (reviews stand in for completed stays).
