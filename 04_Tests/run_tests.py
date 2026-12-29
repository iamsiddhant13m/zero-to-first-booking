"""Phase 4: hypothesis tests on listings_clean. Usage: python run_tests.py <db> <output dir>
'Stalled' = 0 reviews (PROXY: no completed stay seen). Snapshot data, listing age unknown."""
import sys, duckdb, numpy as np, pandas as pd, pathlib
from scipy import stats
import statsmodels.api as sm

db, out = sys.argv[1], pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
df = duckdb.connect(db, read_only=True).execute("SELECT * FROM listings_clean").df()
df["stalled"] = (df.num_reviews == 0).astype(int)
# One base for every test: all listings. States with fewer than 50 listings are pooled as 'Other small states'.
df["state_group"] = np.where(df.groupby("state").listing_id.transform("count") >= 50, df.state, "Other small states")
df["state_median"] = df.groupby("state_group").price_per_night.transform("median")
df["price_ratio"] = df.price_per_night / df.state_median
d = df.copy()

def cramers_v(tab):
    chi2 = stats.chi2_contingency(tab, correction=False)[0]; n = tab.values.sum()
    return np.sqrt(chi2 / (n * (min(tab.shape) - 1)))

rows = []
# H1 price vs stalled: five bands, then far-above vs rest, then logistic regression controlling for state
bands = pd.cut(d.price_ratio, [0, .5, .9, 1.1, 2, 1e9], labels=["<=0.5x", "0.5-0.9x", "0.9-1.1x", "1.1-2x", ">2x"])
t = pd.crosstab(bands, d.stalled)
chi2, p, dof, _ = stats.chi2_contingency(t)
rows.append(("H1a", "No-review share differs across 5 price bands (vs state median)", f"chi2={chi2:.1f}, dof={dof}", p, f"Cramer's V={cramers_v(t):.3f}"))
far = (d.price_ratio > 2).astype(int)
t2 = pd.crosstab(far, d.stalled)
chi2, p, _, _ = stats.chi2_contingency(t2)
share = t2[1] / t2.sum(axis=1)
rows.append(("H1b", "Far above state median (>2x) vs rest", f"no reviews {share[1]*100:.1f}% vs {share[0]*100:.1f}%", p, f"diff={100*(share[1]-share[0]):.1f} pts"))
X = pd.get_dummies(d[["state_group"]], drop_first=True).astype(float)
X["log_price_ratio"] = np.log(d.price_ratio)
X["guests"] = d.guests; X = sm.add_constant(X)
m = sm.Logit(d.stalled, X).fit(disp=0)
b, pv = m.params["log_price_ratio"], m.pvalues["log_price_ratio"]
rows.append(("H1c", "Logit: no reviews ~ log(price/state median) + guests + state", f"odds ratio per 2x price = {np.exp(b*np.log(2)):.2f}", pv, f"95% CI {np.exp(m.conf_int().loc['log_price_ratio']*np.log(2)).round(2).tolist()}"))

# H2 photos shown (floor) vs stalled. Amenities not tested: scrape shows ~8 per listing (capped).
d["photo_band"] = pd.cut(d.photos_in_scrape, [0, 5, 6, 99], labels=["<=5", "6", "7+"])
t = pd.crosstab(d.photo_band, d.stalled); chi2, p, dof, _ = stats.chi2_contingency(t)
sh = t[1] / t.sum(axis=1)
rows.append(("H2a", "No-review share differs by photos shown (<=5 / 6 / 7+)", f"no reviews {sh['<=5']*100:.0f}% / {sh['6']*100:.0f}% / {sh['7+']*100:.0f}%", p, f"Cramer's V={cramers_v(t):.3f}"))
X = pd.get_dummies(d[["state_group"]], drop_first=True).astype(float)
X["photos_7plus"] = (d.photos_in_scrape >= 7).astype(float); X["log_price_ratio"] = np.log(d.price_ratio); X["guests"] = d.guests
m2 = sm.Logit(d.stalled, sm.add_constant(X)).fit(disp=0)
rows.append(("H2b", "Logit: no reviews ~ photos 7+ + price ratio + guests + state", f"odds ratio photos 7+ = {np.exp(m2.params['photos_7plus']):.2f}", m2.pvalues["photos_7plus"], f"95% CI {np.exp(m2.conf_int().loc['photos_7plus']).round(2).tolist()}"))

# H3 states differ; hill vs other (all, and excluding Goa)
d11 = d[d.state_group != "Other small states"]
t = pd.crosstab(d11.state, d11.stalled); chi2, p, dof, _ = stats.chi2_contingency(t)
rows.append(("H3a", "No-review share differs across the 11 states with 50+ listings", f"chi2={chi2:.1f}, dof={dof}", p, f"Cramer's V={cramers_v(t):.3f}"))
big_states = d[d.state_group != "Other small states"]
for lab, sub in (("11 states with 50+ listings", big_states),
                 ("11 states, excluding Goa", big_states[big_states.state != "Goa"]),
                 ("all listings, excluding Goa (sensitivity)", d[d.state != "Goa"])):
    t = pd.crosstab(sub.region_type, sub.stalled); chi2, p, _, _ = stats.chi2_contingency(t)
    sh = t[1] / t.sum(axis=1)
    rows.append(("H3b", f"Hill vs other states, {lab}", f"no reviews: hill {sh['Hill states']*100:.1f}% vs other {sh['Other states']*100:.1f}%", p, f"diff={100*(sh['Hill states']-sh['Other states']):.1f} pts, n={len(sub)}"))

# H5 property size: 5+ bedrooms (villa, large home) vs rest; chi-square over 4 size bands; logit with state + price ratio
d["size_band"] = pd.cut(d.bedrooms, [-1, 1, 2, 4, 99], labels=["0-1", "2", "3-4", "5+"])
t = pd.crosstab(d.size_band, d.stalled); chi2, p, dof, _ = stats.chi2_contingency(t)
sh = t[1] / t.sum(axis=1)
rows.append(("H5a", "No-review share differs across 4 bedroom bands", f"no reviews {sh['0-1']*100:.1f}% / {sh['2']*100:.1f}% / {sh['3-4']*100:.1f}% / {sh['5+']*100:.1f}%", p, f"Cramer's V={cramers_v(t):.3f}"))
X = pd.get_dummies(d[["state_group"]], drop_first=True).astype(float)
X["bed5plus"] = (d.bedrooms >= 5).astype(float); X["log_price_ratio"] = np.log(d.price_ratio)
m3 = sm.Logit(d.stalled, sm.add_constant(X)).fit(disp=0)
rows.append(("H5b", "Logit: no reviews ~ 5+ bedrooms + price ratio + state", f"odds ratio 5+ bedrooms = {np.exp(m3.params['bed5plus']):.2f}", m3.pvalues["bed5plus"], f"95% CI {np.exp(m3.conf_int().loc['bed5plus']).round(2).tolist()}"))

res = pd.DataFrame(rows, columns=["test", "question", "result", "p_value", "effect"])
res["p_value"] = res.p_value.map(lambda x: float(f"{x:.3g}"))
res.to_csv(out / "tests_summary.csv", index=False)
print(f"n used (all listings): {len(d)}")
print(res.to_string(index=False))
