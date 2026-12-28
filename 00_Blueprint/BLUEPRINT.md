# Blueprint: Zero to First Booking

Independent case study: Marketplace Supply Activation, Airbnb India. Stack: SQL, Python, DuckDB, Power BI.

## Question
Why do some new Airbnb listings in India get their first guest and others stall at zero?

## Proxy funnel (labelled PROXY everywhere)
All active listings -> listings with 1+ review -> listings with 10+ reviews. Reviews stand in for completed stays. This is not real booking data.

## Hypotheses
1. Listings priced far above their area median have a lower share with 1+ review.
2. More photos / amenities -> higher share with 1+ review.
3. The stalled-listing share differs between markets (chi-square on proportions plus an effect size).
Stretch: keyword scan of review text, only if the data has it.

## Phases
0 Setup and data check | 1 Problem and users (you write) | 2 Pipeline (DuckDB, clean) | 3 Funnel and segments (SQL, you write first) | 4 Hypothesis tests (Python) | 5 Product docs (metrics tree, RICE, PRD, A/B plan, now/next/later) | 6 Power BI dashboard (summary tables only) | 7 Publish (README, interview notes)

## Rules
- No fabricated numbers. Label every number Observed / Derived / Scenario / Not computable.
- Raw data never on GitHub. Summary tables only in the dashboard.
- A/B test = design and sample size only (no public data can show results).
- Data is a monthly snapshot, never "real-time".
- Say "wrote a PRD and test plan", never "shipped".
- Keep AI_LOG.md: what you asked Claude, what it gave, what you changed or rejected.
