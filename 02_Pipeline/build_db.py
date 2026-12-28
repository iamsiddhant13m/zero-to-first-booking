"""Phase 2: raw Kaggle CSV -> DuckDB clean tables.
Usage: python build_db.py <path to airbnb.csv> <output .duckdb>
Raw data and the .duckdb file stay on your laptop (see .gitignore).
Source: Kaggle "Airbnb Dataset" by Ashish Jangra (CC0). Collected date not stated; file is from 2024.
"""
import sys, duckdb

raw_csv, db_path = sys.argv[1], sys.argv[2]
con = duckdb.connect(db_path)

# Layer 1: raw, untouched
con.execute("DROP TABLE IF EXISTS raw_listings")
con.execute(f"CREATE TABLE raw_listings AS SELECT * FROM read_csv_auto('{raw_csv}', header=true, all_varchar=true)")

# Layer 2: clean India listings. Every rule here is written in DECISION_LOG.md.
con.execute("DROP TABLE IF EXISTS listings_india")
con.execute("""
CREATE TABLE listings_india AS
WITH base AS (
  SELECT
    CAST(id AS VARCHAR)                         AS listing_id,        -- R1 id as text (some ids are 18 digits)
    TRIM(name)                                  AS listing_name,
    TRIM(country)                               AS country,           -- R2 trim: raw has ' India'
    TRIM(address)                               AS address,
    TRY_CAST(reviews AS INTEGER)                AS num_reviews,       -- R3
    CASE WHEN TRIM(rating) = 'New' THEN NULL
         ELSE TRY_CAST(rating AS DOUBLE) END    AS rating,            -- R4 'New' -> NULL
    TRY_CAST(price AS DOUBLE)                   AS price_per_night,   -- R5 local currency, assumed INR
    TRY_CAST(guests AS INTEGER)                 AS guests,
    TRY_CAST(bedrooms AS INTEGER)               AS bedrooms,
    amenities,
    img_links
  FROM raw_listings
  WHERE TRIM(country) = 'India'                                       -- R6 India only
),
parsed AS (
  SELECT *,
    string_split(address, ',')                  AS parts
  FROM base
)
SELECT
  listing_id, listing_name, address, num_reviews, rating, price_per_night, guests, bedrooms,
  -- R7 place = first part of address; state = second-last part, or the first part when address is 'X, India'
  TRIM(parts[1]) AS place,
  CASE
    WHEN len(parts) >= 3 THEN TRIM(parts[len(parts)-1])
    WHEN len(parts) = 2 THEN TRIM(parts[1])
    ELSE 'Unknown' END AS state_raw,
  -- R8 photos shown in the scrape: count of image URLs (a floor, not the true photo count)
  len(regexp_extract_all(COALESCE(img_links,''), 'https://')) AS photos_in_scrape,
  -- R9 amenities offered: items that do not start with 'Unavailable'
  len(list_filter(string_split(COALESCE(amenities,''), ','), lambda x: x <> '' AND NOT starts_with(TRIM(x), 'Unavailable'))) AS amenity_count
FROM parsed
""")
# fix state: 3+ parts -> second last
con.execute("""
UPDATE listings_india SET state_raw = TRIM(string_split(address, ',')[len(string_split(address, ','))-1])
WHERE len(string_split(address, ',')) >= 3
""")
# R10 state names: the raw address uses abbreviations (DL, UK, MH), spelling variants and city names.
# Every mapping is listed here so it can be audited. Anything not listed keeps its raw text.
STATE_MAP = {
  "delhi":"Delhi","new delhi":"Delhi","dl":"Delhi",
  "uk":"Uttarakhand","ut":"Uttarakhand","\u0909\u0924\u094d\u0924\u0930\u093e\u0916\u0923\u094d\u0921":"Uttarakhand","bhimtal":"Uttarakhand","mussoorie":"Uttarakhand","rishikesh":"Uttarakhand",
  "mh":"Maharashtra","\u092e\u0939\u093e\u0930\u093e\u0937\u094d\u091f\u094d\u0930":"Maharashtra","lonavala":"Maharashtra","nasik":"Maharashtra","pune":"Maharashtra","kolhapur":"Maharashtra",
  "jammu & kashmir":"Jammu and Kashmir","jammu and kashmkr":"Jammu and Kashmir","kashmir":"Jammu and Kashmir","srinagar":"Jammu and Kashmir","pahalgam":"Jammu and Kashmir","tangmarg":"Jammu and Kashmir",
  "leh":"Ladakh","ladakh":"Ladakh","likir":"Ladakh","j&k":"Ladakh",
  "hr":"Haryana","gurgaon":"Haryana","sector 57":"Haryana",
  "kl":"Kerala","alappuzha":"Kerala","tn":"Tamil Nadu","hp":"Himachal Pradesh","himachal pradesh":"Himachal Pradesh","jibhi":"Himachal Pradesh",
  "pb":"Punjab","rj":"Rajasthan","ka":"Karnataka","ml":"Meghalaya","noida":"Uttar Pradesh","indore":"Madhya Pradesh",
  "ga":"Goa","north goa":"Goa","south goa":"Goa","siolim goa":"Goa","colva":"Goa",
  "daman and diu":"Dadra and Nagar Haveli and Daman and Diu",
  "india":"Unknown","":"Unknown",
}
con.execute("DROP TABLE IF EXISTS state_map")
con.execute("CREATE TABLE state_map(raw_key VARCHAR, state VARCHAR)")
con.executemany("INSERT INTO state_map VALUES (?, ?)", list(STATE_MAP.items()))
HILL = ('Himachal Pradesh','Uttarakhand','Jammu and Kashmir','Ladakh')   # R11 hill states
con.execute("DROP TABLE IF EXISTS listings_clean")
con.execute(f"""
CREATE TABLE listings_clean AS
SELECT i.*,
  COALESCE(m.state, i.state_raw) AS state,                              -- R10
  CASE WHEN COALESCE(m.state, i.state_raw) IN {HILL} THEN 'Hill states' ELSE 'Other states' END AS region_type,  -- R11
  CASE WHEN i.num_reviews >= 10 THEN 1 ELSE 0 END AS has_10plus,
  CASE WHEN i.num_reviews >= 1  THEN 1 ELSE 0 END AS has_1plus
FROM listings_india i LEFT JOIN state_map m ON lower(trim(i.state_raw)) = m.raw_key
""")

# Reconciliation checks
def one(q): return con.execute(q).fetchone()[0]
checks = [
  ("raw rows", one("SELECT count(*) FROM raw_listings")),
  ("India rows in raw (trimmed country)", one("SELECT count(*) FROM raw_listings WHERE TRIM(country)='India'")),
  ("rows in listings_clean", one("SELECT count(*) FROM listings_clean")),
  ("duplicate listing_id", one("SELECT count(*)-count(DISTINCT listing_id) FROM listings_clean")),
  ("null num_reviews", one("SELECT count(*) FROM listings_clean WHERE num_reviews IS NULL")),
  ("funnel parts add up (0 + 1 + 2-9 + 10+)", one("SELECT sum(CASE WHEN num_reviews=0 THEN 1 WHEN num_reviews=1 THEN 1 WHEN num_reviews BETWEEN 2 AND 9 THEN 1 WHEN num_reviews>=10 THEN 1 ELSE 0 END) FROM listings_clean")),
]
for k, v in checks: print(f"{k}: {v}")
assert checks[1][1] == checks[2][1], "India row count changed during cleaning"
assert checks[3][1] == 0 and checks[4][1] == 0
assert checks[5][1] == checks[2][1]
print("ALL CHECKS PASS")
