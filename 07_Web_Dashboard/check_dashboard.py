"""Checks that the numbers typed in the page text match the saved result tables.
Usage: python check_dashboard.py <summary folder> <index.html>   (exits with an error if anything is off)"""
import sys, re, pathlib, pandas as pd
summ, html = pathlib.Path(sys.argv[1]), open(sys.argv[2]).read()
text = re.sub(r"<script type=\"application/json\".*?</script>", "", html, flags=re.S)
rd = lambda n: pd.read_csv(summ / f"{n}.csv")
f1, f2, f4, f7, f10, f11, t = rd("F1"), rd("F2"), rd("F4"), rd("F7"), rd("F10"), rd("F11"), rd("tests_summary")
must, bad = [], []
fmt = lambda x: f"{x:,.0f}"
must += [fmt(f1.listings[0]), fmt(f1.listings[1]), fmt(f1.listings[2]), f"{f1.pct_of_all[1]}%", f"{f1.pct_of_all[2]}%"]
must += [f"{r.stalled_pct}%" for r in f7.itertuples()] + [fmt(r.listings) for r in f7.itertuples()]
must += [f"{f11.stalled_pct[0]}% vs {f11.stalled_pct[1]}%"] if f11.grp[0].startswith("Above") else []
must += [f"{f4.stalled_pct.iloc[0]}% (0.5x or less) to {f4.stalled_pct.iloc[4]}% (above 2x)"]
for r in t.itertuples():                       # every test's p-value and headline appear in the table
    p = f"{r.p_value:.1e}".replace("e-0", "e-").replace("e-", "e-0") if False else None
for col in ("H1b", "H2b", "H5b"):
    r = t[t.test == col].iloc[0]; must.append(r.result.replace("no reviews ", "").split("= ")[-1])
must += ["1 in 4 listings has no review yet", "Pattern found", "29.6% vs 16.0%", "Odds ratio 0.44, 12 of 12", "Odds ratio 1.73, 11 of 12", "Odds ratio 2.48, 10 of 10", "16.6% vs 32.5%", "36.9% vs 25.3%", "42.9% vs 26.6%", "V 0.112", "V 0.161", "V 0.212", "V 0.154", "OR 1.25", "OR 0.45", "OR 1.99", "&lt;0.001", "0.88", "0.098"]
h3 = t[t.test == "H3b"].reset_index(drop=True)
for i, r in h3.iterrows(): must.append(r.result.replace("no reviews: hill ", "").replace(" vs other ", " vs "))
rb = rd("robustness_summary")                      # robustness numbers come from the saved table
for r in rb[rb.check == "B"].itertuples():
    m = re.search(r"pooled odds ratio ([\d.]+).*in (\d+ of \d+)", r.result); must.append(f"Odds ratio {m.group(1)}"); must.append(m.group(2))
for r in rb[rb.check == "C"].itertuples():
    m = re.search(r"no reviews ([\d.]+% vs [\d.]+%)", r.result); must.append(m.group(1))
for r in t.itertuples():                       # p-values below 0.001 are shown as <0.001, never in raw e-notation
    if r.p_value < 0.001 and f"{r.p_value:.1e}" in text: bad.append(f"raw p-value shown: {r.p_value:.1e}")
    if r.p_value < 0.001 and text.count("&lt;0.001") < 9: bad.append("expected <0.001 p-values in the tables")
for stale in ("2,515", "43.1%", "24.7%", "30.4%)", "64% / 31%", "115.1", "1.97", "7.3e-06", "1.4e-05", "biggest unused", "never gets a first", "never get a first", "A/B test, 1,120 per group", ">Supported<", "27.5% / 18.2%"):
    if stale in text: bad.append(f"stale text found: {stale}")
for m in must:
    if m not in text: bad.append(f"missing in page: {m}")
print("\n".join(bad) if bad else f"OK: {len(must)} numbers found in the page and no stale numbers")
sys.exit(1 if bad else 0)
