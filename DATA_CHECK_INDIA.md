# Data decision: Indian listings (28 Dec 2026)

## What happened
- A free sample from another source (AirROI) had 100 rows and no zero-review listings, so it could not support a funnel.
- Kaggle "Airbnb Dataset" (Ashish Jangra, CC0, 12,800 listings worldwide) was checked and used.

## Observed in that file (checked 28 Dec 2026; raw stays on the laptop)
- 12,805 rows worldwide; **2,779 India rows** (country is stored as " India" with a leading space for most rows; cleaned).
- 716 listings with 0 reviews, 361 with 1, 713 with 2-9, 989 with 10+.
- Top states: Himachal Pradesh 672, Goa 446, Uttarakhand 397, Maharashtra 209, Delhi 184.
- Top places: New Delhi 194, Manali 182, Rishikesh 70, Srinagar 68, Mumbai 62, Jibhi 52, Mussoorie 43, Kasauli 43.
- Columns used: id, rating, reviews, price, address, guests, bedrooms, amenities, img_links.

## Limits (state these in the README)
1. Snapshot date is not stated by the source. The file dates from 2024, so findings describe that snapshot, not today.
2. Listing age and creation date are missing. A listing with 0 reviews may simply be new. Listing ID is used as a rough age proxy (`04_Tests/age_check.py`); the "New" tag only means fewer than 3 reviews.
3. Price is "per night in local currency". INR is assumed, not confirmed.
4. Photos are counted from image links in the scrape (a floor, usually 6). Amenities are capped at about 8 per listing, so they are not used.
5. The scrape may favour listings that appear in search. It is a sample, not every listing in India.
6. The dataset author asks users to follow Airbnb's terms of service. Raw data is not republished here; only aggregates are.
