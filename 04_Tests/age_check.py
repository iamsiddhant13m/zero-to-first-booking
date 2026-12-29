"""Listing-age check. Usage: python age_check.py <db> <output dir>
Listing ID is the only age proxy in the file (Airbnb IDs grow over time; 18-digit IDs are the newest).
Airbnb's 'New' tag is NOT an age signal: it appears when a listing has fewer than 3 reviews (every 'New' listing here has 0-3).
Writes age_by_quintile.csv and age_adjusted.csv."""
import sys, duckdb, numpy as np, pandas as pd, pathlib
import statsmodels.api as sm
db, out = sys.argv[1], pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
d = duckdb.connect(db, read_only=True).execute("SELECT * FROM listings_clean").df()
d["stalled"] = (d.num_reviews == 0).astype(int)
d["log_id"] = np.log10(d.listing_id.astype(float))
d["age_group"] = pd.qcut(d.log_id, 5, labels=["1 oldest", "2", "3", "4", "5 newest"])
q = d.groupby("age_group", observed=True).agg(listings=("stalled", "size"), stalled_pct=("stalled", lambda s: round(100*s.mean(), 1)),
                                               median_reviews=("num_reviews", "median")).reset_index()
q.to_csv(out / "age_by_quintile.csv", index=False)
d["state_group"] = np.where(d.groupby("state").listing_id.transform("count") >= 50, d.state, "Other small states")
d["price_ratio"] = d.price_per_night / d.groupby("state_group").price_per_night.transform("median")
d["photos7"] = (d.photos_in_scrape >= 7).astype(float)
d["beds5"] = (d.bedrooms >= 5).astype(float)
d = d.dropna(subset=["price_ratio", "guests", "log_id"])
rows = []
for name, col in (("7+ photos (vs fewer)", "photos7"), ("5+ bedrooms (vs fewer)", "beds5"), ("Price vs state median (per 2x)", "lp")):
    d["lp"] = np.log2(d.price_ratio)  # one unit = a doubling of price vs the state median
    res = {}
    for label, with_age in (("without age", False), ("with age (listing ID)", True)):
        X = pd.get_dummies(d[["state_group"]], drop_first=True).astype(float)
        X[col] = d[col]
        if col != "lp": X["lp"] = d["lp"]
        X["guests"] = d.guests
        if with_age: X["log_id"] = d.log_id
        m = sm.Logit(d.stalled, sm.add_constant(X)).fit(disp=0)
        ci = np.exp(m.conf_int().loc[col])
        res[label] = (np.exp(m.params[col]), ci[0], ci[1], m.pvalues[col])
    a, b = res["without age"], res["with age (listing ID)"]
    rows.append((name, round(a[0], 2), f"{a[1]:.2f} to {a[2]:.2f}", round(b[0], 2), f"{b[1]:.2f} to {b[2]:.2f}", f"{b[3]:.2g}"))
pd.DataFrame(rows, columns=["factor", "odds ratio (no age control)", "range", "odds ratio (age-adjusted)", "range (age-adjusted)", "p (age-adjusted)"]).to_csv(out / "age_adjusted.csv", index=False)
print(q.to_string(index=False)); print(pd.read_csv(out / "age_adjusted.csv").to_string(index=False))
