# Schema notes: AirROI listings table (Hyderabad page, 83 columns)

Read from the public "View Schema" panel on 28 Dec 2026. First ~77 columns seen; the last few were cut off in my read. No data downloaded.

## Columns that matter for the funnel (Observed from schema)
| Need | Column | Note |
|---|---|---|
| Funnel step 2 and 3 | num_reviews | total reviews. 0 = stalled. 1+ and 10+ are the steps |
| Photos (H2) | photos_count | integer |
| Amenities (H2) | amenities | one text list. Count items in SQL |
| Price (H1) | ttm_avg_rate | trailing 12-month average daily rate |
| Segments | room_type, listing_type, city, state, superhost, instant_book, professional_management, cancellation_policy, min_nights, guests, bedrooms | |
| Quality | rating_overall + 6 sub-ratings, guest_favorite | |
| Geography | latitude, longitude | |

## Risks to handle (Derived from schema, to verify on real data)
1. ttm_avg_rate is likely built from booked days. A listing that never got booked may have no rate. Then H1 compares a biased group. Check how many nulls before using it.
2. No listing "created date" or "first review date" seen in the columns read. Without it, a listing with 0 reviews may be new (not stalled). Check the last 6 columns. If missing, use the Reviews table (review_date) and be honest that listing age is unknown.
3. num_reviews is a lifetime count. Reviews are a proxy for stays, not bookings.
4. Rating and review columns are on the listing page, so they are "as of last crawl".

## Not yet checked
- Reviews table full schema, Calendar table schema.
- Hill-market page link (Dehradun page 404 at the guessed URL).
