"""A/B sample size (Derived, Scenario target). Listings needed per group to detect a drop in the stalled share.
Baseline 25.8% stalled (Observed, snapshot). Two-sided test, power 0.80, equal group sizes.
Run twice: significance 0.05 for one test, and 0.025 when two tests (photos, price) are run (Bonferroni).
Usage: python sample_size.py [output dir]"""
import sys, pathlib, pandas as pd
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize as es
base = 0.258
rows = []
for drop in (3, 4, 5, 6, 7):
    for alpha in (0.05, 0.025):
        n = NormalIndPower().solve_power(es(base, base - drop / 100), alpha=alpha, power=0.8, ratio=1)
        rows.append((drop, round((base - drop / 100) * 100, 1), alpha, round(n)))
df = pd.DataFrame(rows, columns=["drop_points", "target_stalled_pct", "alpha", "listings_per_group"])
print(df.to_string(index=False))
if len(sys.argv) > 1:
    out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); df.to_csv(out / "ab_sizes.csv", index=False)
