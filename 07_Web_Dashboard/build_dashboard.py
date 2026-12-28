"""Builds the dashboard page from the saved summary tables, so no chart number is typed by hand.
Usage: python build_dashboard.py <summary folder> <template.html> <output folder>
Reads F1..F11.csv, ab_sizes.csv and tests_summary.csv, writes summary.json and index.html (template + data).
The prose on the page is checked against the same tables by check_dashboard.py."""
import sys, json, math, pathlib
import pandas as pd

summ, tmpl, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
rd = lambda n: pd.read_csv(summ / f"{n}.csv")
HILL = {"Himachal Pradesh", "Uttarakhand", "Jammu and Kashmir", "Ladakh"}

def wilson(p, n, z=1.96):          # 95% range for a share, so small states show their uncertainty
    p = p / 100; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return round(100 * (c - h), 1), round(100 * (c + h), 1)

f1, f3, f4, f5, f6, f7, f8, f9, f10, f11 = (rd(f"F{i}") for i in (1, 3, 4, 5, 6, 7, 8, 9, 10, 11))
band = lambda s: s.str.replace(r"^\d\s", "", regex=True)
data = {
  "funnel": {"all": int(f1.listings[0]), "p1": int(f1.listings[1]), "p10": int(f1.listings[2])},
  "reviewmix": [{"label": l, "n": int(n)} for l, n in zip(band(f9.review_band), f9.listings)],
  "states": [{"state": r.state, "n": int(r.listings), "stalled": r.stalled_pct, "p10": r.pct_10plus,
              "hill": r.state in HILL, "lo": wilson(r.stalled_pct, r.listings)[0], "hi": wilson(r.stalled_pct, r.listings)[1]}
             for r in f3.sort_values("stalled_pct", ascending=False).itertuples()],
  "price": [{"label": l, "n": int(n), "stalled": s, "p10": p} for l, n, s, p in zip(
      ["0.5x or less", "0.5-0.9x", "About median", "1.1-2x", "Above 2x"], f4.listings, f4.stalled_pct, f4.pct_10plus)],
  "photos": [{"label": l, "n": int(n), "stalled": s} for l, n, s in zip(["5 or fewer", "6 photos", "7 or more"], f6.listings, f6.stalled_pct)],
  "capacity": [{"label": l, "n": int(n), "stalled": s} for l, n, s in zip(band(f5.capacity_band), f5.listings, f5.stalled_pct)],
  "size": [{"label": l, "n": int(n), "stalled": s, "p10": p, "guests": g, "price": pr} for l, n, s, p, g, pr in zip(
      ["0-1 bedroom", "2 bedrooms", "3-4 bedrooms", "5+ bedrooms"], f7.listings, f7.stalled_pct, f7.pct_10plus, f7.median_guests, f7.median_price)],
  "ptype": [{"label": r.inferred_type, "n": int(r.listings), "stalled": r.stalled_pct} for r in f8.itertuples()],
  "gaps": [
    {"name": "Photos", "a": ["7+ photos", float(f10[(f10.factor == "photos") & (f10.grp == "7+ photos")].stalled_pct.iloc[0]), int(f10[(f10.factor == "photos") & (f10.grp == "7+ photos")].listings.iloc[0])],
     "b": ["Under 7", float(f10[(f10.factor == "photos") & (f10.grp == "Under 7 photos")].stalled_pct.iloc[0]), int(f10[(f10.factor == "photos") & (f10.grp == "Under 7 photos")].listings.iloc[0])], "good_first": True},
    {"name": "Price", "a": ["Above 2x", float(f11[f11.grp == "Above 2x median"].stalled_pct.iloc[0]), int(f11[f11.grp == "Above 2x median"].listings.iloc[0])],
     "b": ["Rest", float(f11[f11.grp == "Rest"].stalled_pct.iloc[0]), int(f11[f11.grp == "Rest"].listings.iloc[0])], "good_first": False},
    {"name": "Bedrooms", "a": ["5+", float(f10[(f10.factor == "bedrooms") & (f10.grp == "5+ bedrooms")].stalled_pct.iloc[0]), int(f10[(f10.factor == "bedrooms") & (f10.grp == "5+ bedrooms")].listings.iloc[0])],
     "b": ["Fewer", float(f10[(f10.factor == "bedrooms") & (f10.grp == "Fewer than 5")].stalled_pct.iloc[0]), int(f10[(f10.factor == "bedrooms") & (f10.grp == "Fewer than 5")].listings.iloc[0])], "good_first": False}],
  "ab": [{"drop": int(r.drop_points), "target": r.target_stalled_pct, "alpha": r.alpha, "n": int(r.listings_per_group)} for r in rd("ab_sizes").itertuples()],
  "tests": rd("tests_summary").to_dict("records"),
}
for g in data["gaps"]:                       # numpy -> plain python for json
    for k in ("a", "b"): g[k] = [g[k][0], float(g[k][1]), int(g[k][2])]
(out / "summary.json").write_text(json.dumps(data, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
html = tmpl.read_text().replace("__DATA__", json.dumps(data, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
(out / "index.html").write_text(html)
print("wrote", out / "summary.json", "and", out / "index.html")
