-- Window-function and CTE practice queries on the same data (table: listings_clean).
-- Run them with:  python 03_Funnel_SQL/run_funnel.py zfb.duckdb 03_Funnel_SQL/interview_queries.sql <output folder>
-- Each query has a one-line business reading. "No reviews" = 0 reviews.

-- Q1. Rank the states by their no-review share (RANK window function, states with 50+ listings).
WITH s AS (
  SELECT state, COUNT(*) AS listings, ROUND(100.0 * AVG((num_reviews = 0)::INT), 1) AS no_review_pct
  FROM listings_clean GROUP BY state HAVING COUNT(*) >= 50)
SELECT RANK() OVER (ORDER BY no_review_pct DESC) AS rank_high_to_low, state, listings, no_review_pct
FROM s ORDER BY rank_high_to_low;
-- Reading: Kerala and Haryana sit at the top, Goa at the bottom. Where a listing is matters a lot.

-- Q2. How far each state is from the all-India share (AVG as a window over all rows).
WITH s AS (
  SELECT state, COUNT(*) AS listings, 100.0 * AVG((num_reviews = 0)::INT) AS pct
  FROM listings_clean GROUP BY state HAVING COUNT(*) >= 50)
SELECT state, listings, ROUND(pct, 1) AS no_review_pct,
       ROUND(pct - AVG(pct) OVER (), 1) AS points_vs_average_of_these_states
FROM s ORDER BY points_vs_average_of_these_states DESC;
-- Reading: shows which states are well above or below the typical state, in percentage points.

-- Q3. Price ratio against the listing's own state median (MEDIAN as a window), then no-review share by band.
WITH r AS (
  SELECT num_reviews, price_per_night / MEDIAN(price_per_night) OVER (PARTITION BY state) AS ratio
  FROM listings_clean WHERE price_per_night IS NOT NULL)
SELECT CASE WHEN ratio <= 0.5 THEN '1 up to 0.5x' WHEN ratio <= 0.9 THEN '2 0.5-0.9x' WHEN ratio <= 1.1 THEN '3 about the median'
            WHEN ratio <= 2 THEN '4 1.1-2x' ELSE '5 above 2x' END AS price_vs_state_median,
       COUNT(*) AS listings, ROUND(100.0 * AVG((num_reviews = 0)::INT), 1) AS no_review_pct
FROM r GROUP BY 1 ORDER BY 1;
-- Reading: the gap only shows above 2x the local median, and below that the share is roughly flat. (Uses each state's own median; the main analysis pools states under 50 listings, so 34.3% here vs 33.9% there.)

-- Q4. Price rank inside each state (PERCENT_RANK): is the top tenth of a state's prices worse off?
WITH p AS (
  SELECT state, num_reviews, PERCENT_RANK() OVER (PARTITION BY state ORDER BY price_per_night) AS pr
  FROM listings_clean WHERE price_per_night IS NOT NULL
        AND state IN (SELECT state FROM listings_clean GROUP BY state HAVING COUNT(*) >= 50))
SELECT CASE WHEN pr >= 0.9 THEN 'top 10% of own state' ELSE 'rest' END AS price_position,
       COUNT(*) AS listings, ROUND(100.0 * AVG((num_reviews = 0)::INT), 1) AS no_review_pct
FROM p GROUP BY 1 ORDER BY 1 DESC;
-- Reading: same idea as Q3 with ranks instead of ratios; a second way to look at the price pattern.

-- Q5. Listing age proxy: split listings into five equal groups by listing ID (NTILE) and compare.
WITH a AS (
  SELECT num_reviews, NTILE(5) OVER (ORDER BY TRY_CAST(listing_id AS DOUBLE)) AS age_fifth
  FROM listings_clean)
SELECT age_fifth, COUNT(*) AS listings, ROUND(100.0 * AVG((num_reviews = 0)::INT), 1) AS no_review_pct
FROM a GROUP BY age_fifth ORDER BY age_fifth;
-- Reading: newer listings (higher IDs) have far fewer reviews, so age is a confound to control for.

-- Q6. Step from one bedroom band to the next (LAG): where does the no-review share jump?
WITH b AS (
  SELECT CASE WHEN bedrooms <= 1 THEN '1 0-1' WHEN bedrooms = 2 THEN '2 two' WHEN bedrooms <= 4 THEN '3 3-4' ELSE '4 5+' END AS band,
         ROUND(100.0 * AVG((num_reviews = 0)::INT), 1) AS no_review_pct, COUNT(*) AS listings
  FROM listings_clean WHERE bedrooms IS NOT NULL GROUP BY 1)
SELECT band, listings, no_review_pct,
       ROUND(no_review_pct - LAG(no_review_pct) OVER (ORDER BY band), 1) AS change_vs_previous_band
FROM b ORDER BY band;
-- Reading: the big step is the 5+ bedroom band, the group with only a few hundred listings.

-- Q7. Cumulative view: running count of listings by review count (SUM window with a running frame).
WITH c AS (SELECT LEAST(num_reviews, 10) AS reviews_capped_at_10, COUNT(*) AS listings FROM listings_clean GROUP BY 1)
SELECT reviews_capped_at_10, listings,
       ROUND(100.0 * SUM(listings) OVER (ORDER BY reviews_capped_at_10) / SUM(listings) OVER (), 1) AS cumulative_pct
FROM c ORDER BY 1;
-- Reading: 25.8% of listings have 0 reviews; about 64% have fewer than 10.
