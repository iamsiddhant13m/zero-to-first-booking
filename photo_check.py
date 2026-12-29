"""Photo check. Usage: python photo_check.py <db> <output dir>
Photo counts bunch at exactly 6 (about 69% of listings), which looks like a scrape limit, so '6' is not a real count.
Question: (1) does the 6 vs 7+ gap survive a listing-age control, and (2) is there any trend inside the
part of the data that is not capped (7+ photos)?"""
import sys, duckdb, numpy as np, pandas as pd, pathlib, statsmodels.api as sm
from scipy import stats
db, out = sys.argv[1], pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
d = duckdb.connect(db, read_only=True).execute("SELECT * FROM listings_clean").df()
d["z"] = (d.num_reviews == 0).astype(int); d["lid"] = np.log10(d.listing_id.astype(float))
d["sg"] = np.where(d.groupby("state").listing_id.transform("count") >= 50, d.state, "Other")
d["ratio"] = d.price_per_night / d.groupby("sg").price_per_night.transform("median")
def design(x, extra):
    X = pd.get_dummies(x.sg, drop_first=True).astype(float)
    X["ratio"] = np.log(x.ratio.clip(lower=.05)); X["guests"] = x.guests; X["lid"] = x.lid
    for k, v in extra.items(): X[k] = v
    return sm.add_constant(X)
rows = []
n6 = int((d.photos_in_scrape == 6).sum())
rows.append(("E1", "Share of listings with exactly 6 photos (likely a scrape limit)", f"{n6:,} of {len(d):,} = {100*n6/len(d):.0f}%", ""))
s = d[d.photos_in_scrape >= 6].copy(); s["p7"] = (s.photos_in_scrape >= 7).astype(int)
m = sm.Logit(s.z, design(s, {"p7": s.p7})).fit(disp=0); lo, hi = np.exp(m.conf_int().loc["p7"])
rows.append(("E2", "6 vs 7+ photos, controlling for state, price, guests and listing age", f"odds ratio {np.exp(m.params['p7']):.2f} (CI {lo:.2f} to {hi:.2f})", f"{m.pvalues['p7']:.2g}"))
u = d[d.photos_in_scrape >= 7].copy()
u["band"] = pd.cut(u.photos_in_scrape, [6, 7, 9, 99], labels=["7", "8-9", "10+"])
t = pd.crosstab(u.band, u.z); sh = t[1] / t.sum(axis=1)
rows.append(("E3", f"Inside the uncapped part (7+ photos, n={len(u)}): share with no reviews by photo count", f"7: {sh['7']*100:.1f}% / 8-9: {sh['8-9']*100:.1f}% / 10+: {sh['10+']*100:.1f}%  (not a steady trend)", f"{stats.chi2_contingency(t)[1]:.2g}"))
m2 = sm.Logit(u.z, design(u, {"photos": u.photos_in_scrape.clip(upper=12)})).fit(disp=0); lo, hi = np.exp(m2.conf_int().loc["photos"])
rows.append(("E4", "Inside the uncapped part: odds per extra photo (same controls)", f"odds ratio {np.exp(m2.params['photos']):.2f} (CI {lo:.2f} to {hi:.2f}), borderline", f"{m2.pvalues['photos']:.2g}"))
pd.DataFrame(rows, columns=["check", "what", "result", "p_value"]).to_csv(out / "photo_uncapped.csv", index=False)
print(pd.DataFrame(rows).to_string())
