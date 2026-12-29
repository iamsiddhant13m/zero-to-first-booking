"""Age strata check. Usage: python age_strata.py <db> <output dir>
Listing IDs come in two formats: short (older) and 18-digit (newer). A straight-line age term cannot absorb that jump,
so this compares gaps INSIDE each format, and reports adjusted gaps (in points) with state, guests and ID format controlled.
Writes age_strata.csv and adjusted_gaps.csv."""
import sys, duckdb, numpy as np, pandas as pd, pathlib
import statsmodels.api as sm
db, out = sys.argv[1], pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
d = duckdb.connect(db, read_only=True).execute("SELECT * FROM listings_clean").df()
d["nr"] = (d.num_reviews == 0).astype(int)
d["new_id"] = (d.listing_id.str.len() >= 18).astype(int)
d["log_id"] = np.log10(d.listing_id.astype(float))
d["state_group"] = np.where(d.groupby("state").listing_id.transform("count") >= 50, d.state, "Other small states")
d["price_ratio"] = d.price_per_night / d.groupby("state_group").price_per_night.transform("median")
d["price2x"] = (d.price_ratio > 2).astype(float)
d["beds5"] = (d.bedrooms >= 5).astype(float)
d["photos7"] = (d.photos_in_scrape >= 7).astype(float)
d = d.dropna(subset=["price_ratio", "guests", "bedrooms"])
F = {"Price above 2x state median": "price2x", "5+ bedrooms": "beds5", "7+ photos": "photos7"}
rows = []
for name, col in F.items():
    for lab, sub in (("All listings", d), ("Older ID format", d[d.new_id == 0]), ("Newer 18-digit ID", d[d.new_id == 1])):
        a, b = sub[sub[col] == 1].nr, sub[sub[col] == 0].nr
        rows.append((name, lab, len(sub), len(a), round(100*a.mean(), 1), round(100*b.mean(), 1), round(100*(a.mean()-b.mean()), 1)))
pd.DataFrame(rows, columns=["factor", "group", "listings", "with_factor", "nr_with", "nr_without", "gap_points"]).to_csv(out / "age_strata.csv", index=False)
adj = []
for name, col in F.items():
    X = pd.get_dummies(d[["state_group"]], drop_first=True).astype(float)
    for c in F.values(): X[c] = d[c]          # all three factors together
    X["guests"] = d.guests; X["new_id"] = d.new_id; X["log_id"] = d.log_id
    m = sm.Logit(d.nr, sm.add_constant(X)).fit(disp=0)
    me = m.get_margeff(at="overall").summary_frame().loc[col]
    adj.append((name, round(100*me["dy/dx"], 1), f"{100*me['Conf. Int. Low']:.1f} to {100*me['Cont. Int. Hi.']:.1f}"))
pd.DataFrame(adj, columns=["factor", "adj_gap_points", "range"]).to_csv(out / "adjusted_gaps.csv", index=False)
print(pd.read_csv(out / "age_strata.csv").to_string(index=False)); print(pd.read_csv(out / "adjusted_gaps.csv").to_string(index=False))
