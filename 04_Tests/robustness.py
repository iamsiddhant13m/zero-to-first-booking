"""Robustness checks for the three main patterns (photos, price, size). Usage: python robustness.py <db> <output dir>
Question: do the patterns survive (a) a cleaner photo comparison, (b) comparing within the same state / size,
(c) giving every state equal weight, (d) dropping the three biggest states?"""
import sys, duckdb, numpy as np, pandas as pd, pathlib
from scipy import stats
from statsmodels.stats.contingency_tables import StratifiedTable

db, out = sys.argv[1], pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
d = duckdb.connect(db, read_only=True).execute("SELECT * FROM listings_clean").df()
d["stalled"] = (d.num_reviews == 0).astype(int)
d["sg"] = np.where(d.groupby("state").listing_id.transform("count") >= 50, d.state, "Other small states")
d["ratio"] = d.price_per_night / d.groupby("sg").price_per_night.transform("median")
d["size_band"] = pd.cut(d.bedrooms, [-1, 1, 2, 4, 99], labels=["0-1", "2", "3-4", "5+"])
flags = {"photos": (d.photos_in_scrape >= 7), "price": (d.ratio > 2), "bedrooms": (d.bedrooms >= 5)}
names = {"photos": "7+ photos vs under 7", "price": "price above 2x vs rest", "bedrooms": "5+ bedrooms vs fewer"}
rows = []
def gap(sub, f):  # stalled % flagged vs not flagged
    a, b = sub[f.loc[sub.index]], sub[~f.loc[sub.index]]
    return 100 * a.stalled.mean(), 100 * b.stalled.mean(), len(a), len(b)

# (a) cleaner photo comparison: 6 photos vs 7+ only (drops the 16 listings with 5 or fewer)
s = d[d.photos_in_scrape >= 6]; t = pd.crosstab(s.photos_in_scrape >= 7, s.stalled); p = stats.chi2_contingency(t)[1]
sh = t[1] / t.sum(axis=1)
rows.append(("A", "photos", "Exactly 6 photos vs 7+ (drops 16 listings with 5 or fewer)", f"no reviews {sh[False]*100:.1f}% vs {sh[True]*100:.1f}%", p))

# (b) same-state and same-size comparisons: Mantel-Haenszel pooled odds ratio + how many strata agree
for key, f in flags.items():
    for strat, col in (("same state", "sg"), ("same size band" if key != "bedrooms" else "same state and price band", "size_band" if key != "bedrooms" else None)):
        if col is None:
            d["_pb"] = pd.cut(d.ratio, [0, .9, 1.1, 1e9], labels=False); groups = d.groupby(["sg", "_pb"])
        else: groups = d.groupby(col, observed=True)
        tabs, agree, used = [], 0, 0
        for _, g in groups:
            ff = f.loc[g.index]
            if ff.sum() < 5 or (~ff).sum() < 5: continue
            tab = np.array([[((g.stalled == 1) & ff).sum(), ((g.stalled == 0) & ff).sum()], [((g.stalled == 1) & ~ff).sum(), ((g.stalled == 0) & ~ff).sum()]])
            if (tab == 0).any(): tab = tab + 0.5
            tabs.append(tab); used += 1
            agree += (tab[0, 0] / tab[0].sum() > tab[1, 0] / tab[1].sum()) == (key != "photos")
        st = StratifiedTable(tabs); lo, hi = st.oddsratio_pooled_confint()
        rows.append(("B", key, f"{names[key]}, compared {strat}", f"pooled odds ratio {st.oddsratio_pooled:.2f} (CI {lo:.2f} to {hi:.2f}); same direction in {agree} of {used} groups", st.test_null_odds().pvalue))

# (c) every state group counts equally
w = 1 / d.groupby("sg").listing_id.transform("count")
for key, f in flags.items():
    a = np.average(d.stalled[f], weights=w[f]) * 100; b = np.average(d.stalled[~f], weights=w[~f]) * 100
    rows.append(("C", key, f"{names[key]}, every state weighted equally", f"no reviews {a:.1f}% vs {b:.1f}% (unweighted: {d.stalled[f].mean()*100:.1f}% vs {d.stalled[~f].mean()*100:.1f}%)", np.nan))

# (d) drop each of the three biggest states in turn
for st_name in ("Himachal Pradesh", "Goa", "Uttarakhand"):
    s = d[d.state != st_name]
    for key, f in flags.items():
        a, b, na, nb = gap(s, f); t = pd.crosstab(f.loc[s.index], s.stalled); p = stats.chi2_contingency(t)[1]
        rows.append(("D", key, f"{names[key]}, without {st_name} (n={len(s)})", f"no reviews {a:.1f}% vs {b:.1f}%", p))

res = pd.DataFrame(rows, columns=["check", "pattern", "what", "result", "p_value"])
res["p_value"] = res.p_value.map(lambda x: float(f"{x:.3g}") if pd.notna(x) else x)
res.to_csv(out / "robustness_summary.csv", index=False)
pd.set_option("display.width", 250, "display.max_colwidth", 140); print(res.to_string(index=False))
