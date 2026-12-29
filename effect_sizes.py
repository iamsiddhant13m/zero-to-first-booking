"""Effect sizes in percentage points with 95% ranges. Usage: python effect_sizes.py <db> <output dir>
Gap = share with no reviews in group A minus group B. Range = 95% interval for the gap (normal approximation).
Also counts the tests run, for the multiple-testing note."""
import sys, duckdb, numpy as np, pandas as pd, pathlib
db, out = sys.argv[1], pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
d = duckdb.connect(db, read_only=True).execute("SELECT * FROM listings_clean").df()
d["z"] = (d.num_reviews == 0).astype(int)
d["sg"] = np.where(d.groupby("state").listing_id.transform("count") >= 50, d.state, "Other")
d["ratio"] = d.price_per_night / d.groupby("sg").price_per_night.transform("median")
hill = d.region_type == "Hill states"
comps = [
 ("Price above 2x the state median vs the rest", d.ratio > 2, d),
 ("5+ bedrooms vs fewer", d.bedrooms >= 5, d),
 ("5+ bedrooms vs fewer, without the 7+ bedroom rows", d.bedrooms >= 5, d[d.bedrooms < 7]),
 ("7+ photos vs fewer than 7 (directional)", d.photos_in_scrape >= 7, d),
 ("Hill states vs other states, all listings", hill, d),
 ("Hill states vs other states, without Goa", hill, d[d.state != "Goa"]),
]
rows = []
for name, flag, sub in comps:
    f = flag.loc[sub.index]; a, b = sub.z[f], sub.z[~f]
    pa, pb, na, nb = a.mean(), b.mean(), len(a), len(b)
    se = np.sqrt(pa*(1-pa)/na + pb*(1-pb)/nb); gap = 100*(pa-pb)
    rows.append((name, round(100*pa, 1), na, round(100*pb, 1), nb, round(gap, 1), f"{gap-196*se:.1f} to {gap+196*se:.1f}"))
pd.DataFrame(rows, columns=["comparison", "group_a_pct", "n_a", "group_b_pct", "n_b", "gap_points", "range_95"]).to_csv(out / "effect_sizes.csv", index=False)
print(pd.DataFrame(rows).to_string())
