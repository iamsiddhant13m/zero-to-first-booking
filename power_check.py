"""Power appendix by simulation. Usage: python power_check.py <output dir>
Checks the A/B sample size in ab_sizes.csv by simulation instead of a formula: with the planned group size, how often does a
two-sided test at the 5% level find a real drop (power), and how often does it find a drop when there is none (false alarms)?
Baseline 25.8% of new listings with no review. Seeded, so reruns give the same table."""
import sys, numpy as np, pandas as pd, pathlib
from scipy import stats
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(2026); base, trials = 0.258, 4000
def run(n, drop):
    a = rng.binomial(n, base, trials); b = rng.binomial(n, base - drop, trials)
    p1, p2, p = a / n, b / n, (a + b) / (2 * n); se = np.sqrt(2 * p * (1 - p) / n)
    z = (p1 - p2) / se; return float((np.abs(z) > 1.96).mean())
rows = []
for n in (300, 600, 1119, 1500):
    for drop in (0.0, 0.03, 0.05):
        r = run(n, drop); rows.append((n, round(100 * drop), "false alarms" if drop == 0 else "power", f"{100*r:.0f}%"))
df = pd.DataFrame(rows, columns=["listings_per_group", "true_drop_points", "what", "share_of_4000_runs_flagged"])
df.to_csv(out / "power_simulation.csv", index=False); print(df.to_string(index=False))
