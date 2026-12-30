# AI log

Short honest log of how AI (Claude) was used. The analysis was run on the real data with code; every number is reproducible from the scripts.

| Date | Phase | What I asked Claude | What it gave | What I changed or rejected |
|---|---|---|---|---|
| 2026-12-28 | 0 | Set up repo, check the data source, write a blueprint | Repo, .gitignore, data check, blueprint | Switched data source after the AirROI samples failed the check |
| 2026-12-28 | 2-4 | Build the DuckDB pipeline, SQL funnel, hypothesis tests | Scripts with reconciliation checks, tests, A/B sizes | Asked for a review of weak points; accepted fixes below |
| 2026-12-28 | Review | Find bottlenecks and weak points | List of issues: two bases, messy states, wording, small samples, photo cap, A/B gaps | Moved to one base, state map, honest wording, CI whiskers, robustness checks |
| 2026-12-28 | 5-6 | Design the dashboard and solution | Three-slide web dashboard, segment playbook, 45-day plan | Chose palette, made the solution slide compact, made the Host Experiment Kit the main test with the A/B test as the platform version |
| 2026-12-28 | 7 | Prepare the GitHub upload | README, results generated from tables, logs | Reviewed README and results before publishing |
| 2026-12-29 | 8 | Audit the public repo and dashboard for leaks, bottlenecks and loose ends | Findings: no secrets or raw data; missing licence, requirements file and run steps; unreadable diagram; e-notation p-values; stale log lines | Accepted all fixes; kept the list of fixes in the commit history |
| 2026-12-29 | 9 | Independent review from five angles (failure analyst, first-principles, expansionist, outsider, executor), then fix what was real | Issues: listing-age confound, photo cap, price units, causal wording, README opening, jargon, many uncorrected tests | Checked each claim against the data. Dropped one wrong claim (that Airbnb's "New" tag is an age signal). Fixed the rest, and fixed a scaling bug and a stale database in my own new checks. See Z-020 to Z-032 |
