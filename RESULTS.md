# Results (Phase 3 and 4)

Data: Kaggle "Airbnb Dataset" (CC0), India rows only: **2,779 listings** (Observed). Single snapshot, date of scrape not stated (file is from 2024). **Stalled = 0 reviews.** Reviews are a PROXY for completed stays. Listing age is unknown, so some stalled listings may simply be new.

## Funnel (Observed counts, Derived %)
| Step | Listings | % of all |
|---|---|---|
| All listings | 2,779 | 100.0 |
| 1+ reviews | 2,063 | 74.2 |
| 10+ reviews | 989 | 35.6 |

Stalled (0 reviews): 716 listings (25.8%). Reconciled: pandas count on the raw file gives the same 2,779 / 2,063 / 989.

## Hill states vs others (Observed)
Hill states = Himachal Pradesh, Uttarakhand, Jammu and Kashmir.
| Region | Listings | Stalled % | 10+ reviews % |
|---|---|---|---|
| Hill states | 1,130 | 30.6 | 25.5 |
| Other states | 1,649 | 22.4 | 42.5 |

## By state (50+ listings)
| State | Listings | Stalled % | 10+ reviews % |
|---|---|---|---|
| Haryana | 102 | 43.1 | 22.5 |
| Kerala | 149 | 40.9 | 24.2 |
| Jammu and Kashmir | 61 | 37.7 | 18.0 |
| Uttarakhand | 397 | 32.7 | 25.7 |
| Rajasthan | 166 | 29.5 | 33.7 |
| Uttar Pradesh | 65 | 29.2 | 24.6 |
| Himachal Pradesh | 672 | 28.7 | 26.0 |
| Delhi | 184 | 26.6 | 33.7 |
| Tamil Nadu | 64 | 26.6 | 31.3 |
| Maharashtra | 209 | 22.0 | 44.0 |
| Goa | 446 | 9.2 | 60.3 |

## Hypothesis tests (states with 50+ listings, n = 2,515)
| Test | Result | p-value | Effect |
|---|---|---|---|
| H1 Price vs state median, 5 bands | stalled rises from 21.4% (<=0.5x) to 34.4% (>2x) | 1.4e-05 | Cramer's V 0.105 (small) |
| H1 >2x vs rest | 34.4% vs 24.2% | 9.7e-07 | +10.1 points |
| H1 Logit, controls: state, guests | odds ratio 1.24 per doubling of price | 7.5e-09 | 95% CI 1.15 to 1.34 |
| H2 Photos shown (<=5 / 6 / 7+; the <=5 group has only 16 listings) | stalled 64% / 31% / 17% | 2.8e-14 | Cramer's V 0.158 |
| H2 Logit, controls: price, guests, state | odds ratio 0.45 for 7+ photos | 1.9e-12 | 95% CI 0.36 to 0.56 |
| H3 States differ | chi2 = 115.1, dof 10 | 4.9e-20 | Cramer's V 0.214 (medium-small) |
| H3 Hill vs other, all states | 30.6% vs 23.5% | 7.9e-05 | +7.1 points |
| H3 Hill vs other, excluding Goa | 30.6% vs 30.4% | 0.93 | +0.3 points (none) |

## What this says (and does not say)
1. Pricing far above the local median goes with more stalled listings, also after controlling for state and capacity. This is association, not proof that cutting price creates a first guest.
2. Listings showing more photos stall less (odds ratio 0.45). Photos here are the image links in the scrape, a floor of the true photo count, so treat this as directional.
3. The hill-vs-other gap is almost all Goa. Goa has only 9.2% stalled listings. Without Goa, hill and other states are the same (30.6% vs 30.4%). So "hill stays stall more" is not supported once Goa is set aside.
4. Amenities were NOT tested: the scrape lists about 8 amenities per listing for 65% of rows, so the count is capped and not informative.
5. Not computable here: real bookings, listing age, time to first booking, conversion.
