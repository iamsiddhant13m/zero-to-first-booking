-- Phase 3. Proxy funnel (reviews stand in for completed stays). Run on table listings_clean.
-- Label: every number below is Observed (counted from the file). Rates are Derived.

-- F1 Overall funnel
SELECT 'All listings' AS step, count(*) AS listings, 100.0 AS pct_of_all FROM listings_clean
UNION ALL SELECT '1+ reviews', sum(has_1plus), round(100.0*sum(has_1plus)/count(*),1) FROM listings_clean
UNION ALL SELECT '10+ reviews', sum(has_10plus), round(100.0*sum(has_10plus)/count(*),1) FROM listings_clean;

-- F2 Funnel by region type (hill states vs other)
SELECT region_type, count(*) AS listings,
       sum(has_1plus) AS with_1plus, sum(has_10plus) AS with_10plus,
       round(100.0*(1-sum(has_1plus)::DOUBLE/count(*)),1) AS stalled_pct,
       round(100.0*sum(has_10plus)::DOUBLE/count(*),1) AS pct_10plus
FROM listings_clean GROUP BY region_type ORDER BY listings DESC;

-- F3 Funnel by state (states with 50+ listings, so the percentages are not noise)
SELECT state, count(*) AS listings, sum(has_1plus) AS with_1plus, sum(has_10plus) AS with_10plus,
       round(100.0*(1-sum(has_1plus)::DOUBLE/count(*)),1) AS stalled_pct,
       round(100.0*sum(has_10plus)::DOUBLE/count(*),1) AS pct_10plus
FROM listings_clean GROUP BY state HAVING count(*) >= 50 ORDER BY stalled_pct DESC;

-- F4 Price band within the same state: price vs the state median (window function).
-- States with fewer than 50 listings are pooled as one group, so every listing has a stable median to compare with.
WITH g AS (
  SELECT *, CASE WHEN state IN (SELECT state FROM listings_clean GROUP BY state HAVING count(*)>=50)
                 THEN state ELSE 'Other small states' END AS state_group
  FROM listings_clean
), s AS (
  SELECT *, median(price_per_night) OVER (PARTITION BY state_group) AS state_median
  FROM g
), b AS (
  SELECT *, CASE WHEN price_per_night <= 0.5*state_median THEN '1 Far below (<=0.5x)'
                 WHEN price_per_night <= 0.9*state_median THEN '2 Below (0.5-0.9x)'
                 WHEN price_per_night <= 1.1*state_median THEN '3 About median (0.9-1.1x)'
                 WHEN price_per_night <= 2.0*state_median THEN '4 Above (1.1-2x)'
                 ELSE '5 Far above (>2x)' END AS price_band
  FROM s
)
SELECT price_band, count(*) AS listings,
       round(100.0*(1-sum(has_1plus)::DOUBLE/count(*)),1) AS stalled_pct,
       round(100.0*sum(has_10plus)::DOUBLE/count(*),1) AS pct_10plus
FROM b GROUP BY price_band ORDER BY price_band;

-- F5 Guest capacity band (amenities are NOT used: the scrape shows only about 8 per listing, so counts are capped)
SELECT CASE WHEN guests <= 2 THEN '1 1-2 guests' WHEN guests <= 4 THEN '2 3-4 guests'
            WHEN guests <= 6 THEN '3 5-6 guests' ELSE '4 7+ guests' END AS capacity_band,
       count(*) AS listings,
       round(100.0*(1-sum(has_1plus)::DOUBLE/count(*)),1) AS stalled_pct,
       round(100.0*sum(has_10plus)::DOUBLE/count(*),1) AS pct_10plus
FROM listings_clean GROUP BY 1 ORDER BY 1;

-- F6 Photos shown in the scrape (floor of the true count)
SELECT CASE WHEN photos_in_scrape <= 5 THEN '1 <=5' WHEN photos_in_scrape = 6 THEN '2 six'
            ELSE '3 7+' END AS photo_band, count(*) AS listings,
       round(100.0*(1-sum(has_1plus)::DOUBLE/count(*)),1) AS stalled_pct
FROM listings_clean GROUP BY 1 ORDER BY 1;

-- F7 Property size band (bedrooms). 5+ bedrooms = villas and large homes (group demand)
SELECT CASE WHEN bedrooms <= 1 THEN '1 0-1 bedroom' WHEN bedrooms = 2 THEN '2 2 bedrooms'
            WHEN bedrooms <= 4 THEN '3 3-4 bedrooms' ELSE '4 5+ bedrooms' END AS size_band,
       count(*) AS listings,
       round(100.0*(1-sum(has_1plus)::DOUBLE/count(*)),1) AS stalled_pct,
       round(100.0*sum(has_10plus)::DOUBLE/count(*),1) AS pct_10plus,
       median(guests) AS median_guests, median(price_per_night) AS median_price
FROM listings_clean GROUP BY 1 ORDER BY 1;

-- F8 Property type INFERRED from words in the listing name (no type column in the file; rough guide only)
WITH t AS (
  SELECT *, CASE
    WHEN regexp_matches(lower(listing_name), 'hostel|dorm|bunk|backpack') THEN 'Hostel or dorm'
    WHEN regexp_matches(lower(listing_name), 'villa') THEN 'Villa'
    WHEN regexp_matches(lower(listing_name), 'apartment|flat\b|studio|bhk|condo') THEN 'Apartment or flat'
    WHEN regexp_matches(lower(listing_name), 'homestay|home stay|private room|\broom\b') THEN 'Homestay or room'
    WHEN regexp_matches(lower(listing_name), 'cottage|cabin|hut|treehouse|a-?frame|glamp|tent|camp') THEN 'Cottage, cabin or hut'
    WHEN regexp_matches(lower(listing_name), 'resort|farm|estate|haveli|palace') THEN 'Resort or farm'
    ELSE 'No type word in name' END AS inferred_type
  FROM listings_clean)
SELECT inferred_type, count(*) AS listings,
       round(100.0*(1-sum(has_1plus)::DOUBLE/count(*)),1) AS stalled_pct,
       round(100.0*sum(has_10plus)::DOUBLE/count(*),1) AS pct_10plus
FROM t GROUP BY 1 ORDER BY stalled_pct;

-- F9 Review mix (feeds the donut): 0 / exactly 1 / 2-9 / 10+
SELECT CASE WHEN num_reviews=0 THEN '1 0 reviews (no reviews yet)' WHEN num_reviews=1 THEN '2 Exactly 1 review'
            WHEN num_reviews<=9 THEN '3 2 to 9 reviews' ELSE '4 10+ reviews' END AS review_band,
       count(*) AS listings
FROM listings_clean GROUP BY 1 ORDER BY 1;

-- F10 Gap pairs on all listings: 7+ photos vs fewer; 5+ bedrooms vs fewer
SELECT 'photos' AS factor, CASE WHEN photos_in_scrape>=7 THEN '7+ photos' ELSE 'Under 7 photos' END AS grp,
       count(*) AS listings, round(100.0*(1-sum(has_1plus)::DOUBLE/count(*)),1) AS stalled_pct FROM listings_clean GROUP BY 1,2
UNION ALL
SELECT 'bedrooms', CASE WHEN bedrooms>=5 THEN '5+ bedrooms' ELSE 'Fewer than 5' END,
       count(*), round(100.0*(1-sum(has_1plus)::DOUBLE/count(*)),1) FROM listings_clean GROUP BY 1,2
ORDER BY 1,2;

-- F11 Price gap on the same base: above 2x state-group median vs the rest
WITH g AS (
  SELECT *, CASE WHEN state IN (SELECT state FROM listings_clean GROUP BY state HAVING count(*)>=50)
                 THEN state ELSE 'Other small states' END AS state_group FROM listings_clean
), s AS (SELECT *, price_per_night / median(price_per_night) OVER (PARTITION BY state_group) AS ratio FROM g)
SELECT CASE WHEN ratio>2 THEN 'Above 2x median' ELSE 'Rest' END AS grp, count(*) AS listings,
       round(100.0*(1-sum(has_1plus)::DOUBLE/count(*)),1) AS stalled_pct FROM s GROUP BY 1 ORDER BY 1;
