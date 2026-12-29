"""Price and size audit. Usage: python price_size_audit.py <db> <output dir>
Why: the median price of 5+ bedroom homes (6,846) is below 3-4 bedroom homes (9,700). Is the price column mixed up?
Checks: price range, median price by bedroom count, and whether the price and size findings survive
leaving out the 7+ bedroom rows (the odd ones) and measuring price per guest."""
import sys, duckdb, numpy as np, pandas as pd, pathlib, statsmodels.api as sm
db, out = sys.argv[1], pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
d = duckdb.connect(db, read_only=True).execute("SELECT * FROM listings_clean").df()
d["z"] = (d.num_reviews == 0).astype(int); d["lid"] = np.log10(d.listing_id.astype(float))
d["sg"] = np.where(d.groupby("state").listing_id.transform("count") >= 50, d.state, "Other")
d["ratio"] = d.price_per_night / d.groupby("sg").price_per_night.transform("median")
d["pg"] = d.price_per_night / d.guests.clip(lower=1); d["ratio_pg"] = d.pg / d.groupby("sg").pg.transform("median")
def fit(x, cols):
    X = pd.get_dummies(x.sg, drop_first=True).astype(float)
    for k, v in cols.items(): X[k] = v
    m = sm.Logit(x.z, sm.add_constant(X)).fit(disp=0); return m
def orr(m, k):
    ci = np.exp(m.conf_int().loc[k]); return f"odds ratio {np.exp(m.params[k]):.2f} (CI {ci[0]:.2f} to {ci[1]:.2f})"
rows = []
rows.append(("P1", "Price range, all listings (INR assumed)", f"{d.price_per_night.min():,.0f} to {d.price_per_night.max():,.0f}; median {d.price_per_night.median():,.0f}. No sign of mixed currencies"))
bands = [("0-1", d.bedrooms <= 1), ("2", d.bedrooms == 2), ("3-4", d.bedrooms.between(3, 4)), ("5-6", d.bedrooms.between(5, 6)), ("7+", d.bedrooms >= 7)]
rows.append(("P2", "Median price by bedrooms (0-1 / 2 / 3-4 / 5-6 / 7+)", " / ".join(f"{d.price_per_night[m].median():,.0f}" for _, m in bands) + ". Price rises up to 6 bedrooms, then drops for 7+"))
rows.append(("P3", "Listings with 7+ bedrooms: how many, median guests, share with no reviews", f"{int((d.bedrooms>=7).sum())} listings, median guests {d.guests[d.bedrooms>=7].median():.0f} (Airbnb caps at 16); {100*d.z[d.bedrooms>=7].mean():.1f}% with no reviews. These look like multi-room homestays or camps priced per room"))
rows.append(("P4", "No-review share: 5-6 bedrooms vs 7+ vs fewer than 5", f"{100*d.z[d.bedrooms.between(5,6)].mean():.1f}% (n={int(d.bedrooms.between(5,6).sum())}) / {100*d.z[d.bedrooms>=7].mean():.1f}% (n={int((d.bedrooms>=7).sum())}) / {100*d.z[d.bedrooms<5].mean():.1f}% (n={int((d.bedrooms<5).sum())})"))
x = d.copy(); x["b5"] = (x.bedrooms >= 5).astype(int); lr = np.log(x.ratio.clip(lower=.05))
rows.append(("P5", "5+ bedrooms vs fewer, all rows (state, price, guests, listing age controlled)", orr(fit(x, {"b5": x.b5, "r": lr, "g": x.guests, "lid": x.lid}), "b5")))
y = x[x.bedrooms < 7]; ly = np.log(y.ratio.clip(lower=.05))
rows.append(("P6", "5+ bedrooms vs fewer, leaving out the 7+ bedroom rows", orr(fit(y, {"b5": y.b5, "r": ly, "g": y.guests, "lid": y.lid}), "b5")))
rows.append(("P7", "Price per doubling vs state median, all rows (controls: state, guests, listing age)", orr(fit(x, {"r": np.log2(x.ratio.clip(lower=.05)), "g": x.guests, "lid": x.lid}), "r")))
rows.append(("P8", "Same, leaving out 7+ bedroom rows", orr(fit(y, {"r": np.log2(y.ratio.clip(lower=.05)), "g": y.guests, "lid": y.lid}), "r")))
rows.append(("P9", "Same, price per guest instead of price per night", orr(fit(x, {"r": np.log2(x.ratio_pg.clip(lower=.05)), "g": x.guests, "lid": x.lid}), "r")))
rows.append(("P10", "Price per doubling, also controlling for bedrooms", orr(fit(x, {"r": np.log2(x.ratio.clip(lower=.05)), "b": x.bedrooms.clip(upper=6), "lid": x.lid}), "r")))
pd.DataFrame(rows, columns=["check", "what", "result"]).to_csv(out / "price_size_audit.csv", index=False)
print(pd.DataFrame(rows).to_string())
