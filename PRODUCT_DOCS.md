# Product docs: help new Indian hosts get their first review

Independent case study. Not Airbnb work. Numbers come from RESULTS.md (Observed or Derived). Impact and effort scores are my judgement (Scenario), not measured.

## 1. Problem
About 1 in 4 Indian listings in the sample (25.8% of 2,779) has no review yet, and only 35.6% reach 10 reviews. Listing dates are not in the file; a listing-ID age check shows newer listings are far more likely to have no reviews (11.2% oldest fifth vs 50.0% newest), but the main patterns hold after adjusting for it. Listings with no reviews cluster at prices far above the local median (33.9% when above 2x vs 23.2%), at listings that show fewer photos (30.0% with under 7 vs 16.0% with 7+; photo counts bunch at 6, so this is directional) and in 5+ bedroom homes (44.5% vs 24.0%). These are associations. They held within the same state, within the same size, with every state weighted equally, and with any one big state dropped.

## 2. Metrics tree
- North star: share of new listings that get a first completed stay within 60 days (proxy here: 1+ reviews).
  - Visibility: search impressions per new listing, click-through rate
  - Conversion: listing page view to booking request, acceptance
  - Listing quality: photos, price vs local median, response time
  - Guardrails: cancellation rate, guest rating, host churn

## 3. Opportunities and RICE (Scenario scores, hypothesis-generating)
These scores are my own estimates, not measured results. They only rank ideas worth testing.
Reach (1-10), Impact (0.5-3), Confidence (50-100%), Effort in person-weeks. Score = Reach x Impact x Confidence / Effort.
| Idea | Reach | Impact | Confidence | Effort | RICE |
|---|---|---|---|---|---|
| Price guide: show the local median range at the price step | 8 | 2 | 70% | 3 | 3.7 |
| Photo checklist: prompt for 7+ photos before publishing | 9 | 1 | 50% | 2 | 2.3 |
| Group package and guest-only event for 5+ bedroom homes (pilot) | 2 | 2 | 50% | 3 | 0.7 |
| Launch discount for first 3 stays | 6 | 2 | 50% | 5 | 1.2 |
Confidence is capped at 70% for price (association only) and 50% for photos (a hint only: photo counts are capped at 6 in the data). Dropped: hill-only coaching (the hill gap is mostly Goa).

## 4. PRD (one page)
- Goal: raise the share of new listings with a first stay in 14 days (first review as proxy until bookings are recorded).
- Users: first-time hosts in India, especially outside Goa and metros.
- Scope v1: (a) price guidance against the local median, (b) a 7-photo checklist before publish.
- Out of scope: discounts, paid ads, host coaching.
- Success metric: first stay within 14 days. Guardrails: cancellation rate, guest rating, time to publish a listing.
- Risks: price guidance may push hosts to underprice; photo prompts may slow publishing.

## 5. Test plan (designed, not run; no results exist)
**Main test: the Host Experiment Kit.** One host, one change (photos to 7+, or price toward the local median). Note views, enquiries and bookings for 14 days before, make the change, note the same for 14 days after. Keep it if enquiries or bookings rise by about a quarter or more with no holiday or event in between. Best version: a host with two similar listings changes only one. It gives a signal for one host, not proof.

**Stronger version for a platform with its own data: A/B test.**
- Unit: new listing, randomised 50/50 at creation, mixed by state group and size.
- Primary metric: first booking within 14 days (first review as proxy).
- Guardrails: time to publish, host cancellations, rating, price changes.
- Size (alpha 0.05, power 0.8): 1,119 per group for a 5-point drop from the 25.8% baseline (shown as 1,120); 1,355 per group if photos and price are both tested (alpha 0.025 each). The 5-point target is an assumption. The baseline has no time window, so it is re-measured from platform history first.
- Decision rule set before the test; read the result once at the planned size; check the 50/50 split.
- Threats: hosts in one market compete, season (run both groups in the same weeks), novelty (re-read at 30 days).
- If random assignment is impossible: matched comparison (same state, size, price band), labelled weaker evidence.

**Season and group offers** cannot be tested yet (no dates or calendar in the data). Record creation date, first-booking date and group size first, then use the same kit or a matched pilot on 5+ bedroom homes (guest-only events, Airbnb policy and noise rules first).

## What I would do with real Airbnb data
- Use listing creation dates and booking records to measure time to first booking, instead of reviews as a stand-in.
- Randomise a price guide and a photo prompt on new listings (A/B test) so cause can be separated from season and ranking.
- Size the test from the real baseline, then start with a two-week pilot in one city.
- Add a control group to any host-level test: the Host Experiment Kit alone is a first look, not proof.

## 6. Now / Next / Later
- Now: photo checklist (cheap to build; the evidence is only a hint, so test it first).
- Next: price guide with the local median; record dates and group size.
- Later: season prompts and the large-home pilot; first-stay incentives.
