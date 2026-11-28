# Envelope results: critique and fix plan (2026-11-28)

Status: review of the 24 event runs (8 events x freight, passenger, combined) on frozen network A, code `a9ce7b3`. Nothing here changes a result; it lists what to check or fix before any number is cited.

Numbers below are read from `results/viz/results_long.csv` on `viz/envelope-panels` (`ca986a3`). "Verified" means read from that table; "Hypothesis" means not yet tested.

## Where the results are
- Figures (PNG + PDF): `c:\Users\akothaw\Desktop\ResiFlow\.worktrees\viz-envelope-panels\results\viz\advisor_package\envelope\`
- Long table: `c:\Users\akothaw\Desktop\ResiFlow\.worktrees\viz-envelope-panels\results\viz\results_long.csv`
- Pulled run tables: `c:\Users\akothaw\Desktop\ResiFlow\.worktrees\viz-envelope-panels\results\viz\envelope_pull\`
- Guide: `...\viz-envelope-panels\results\viz\ENVELOPE_FIGURES.md`; descriptive table: `...\results\viz\envelope_descriptive_table.md`
- Hopper: raw runs `/scratch/akothaw/multimodal_hazard_data/results/{disruption,damage,rerouting}_analysis/finalA_<case>_<ev>/`; exports `/scratch/akothaw/multimodal_hazard_data/envelope_tables/`; commodity split `/scratch/akothaw/multimodal_hazard_data/stage2_scripts/commodity_split_20261126/`

## Verified numbers (rerouting days 0-14, USD M; isolation full trapezoid, USD M)
| Event | Direct | PX rerouting | FR rerouting | PX isolation | FR isolation | PX isolated trips day 0 |
|---|---|---|---|---|---|---|
| 304 Harvey | 1,469 | 350.5 | 89.2 | 5,917 | 283 | 1.59 M |
| 305 Sandy | 825 | 328.2 | 4.6 | 3,219 | 94 | 1.76 M |
| 403 NM quake | 1,080 | 0 | 0 | 0 | 0 | 0 |
| 404 Cascadia quake | 1,969 | 0 | 0 | 0 | 0 | 0 |
| 503 NM landslide | 2,018 | 1.1 | 0.3 | 4.5 | 1.0 | 2,435 |
| 502 Cascadia landslide | 5,573 | 321.9 | 97.0 | 30.8 | 15.4 | 16,770 |
| 601 Jonas | 8.2 | 183.2 | 24.9 | 3,422 | 185 | 1.87 M |
| 603 Elliott | 80.8 | 351.9 | 14.9 | 41,278 | 2,843 | 22.5 M |

## Critique

### 1. Passenger rerouting does not scale with the hazard (highest priority)
Verified: passenger rerouting is 328-352 M for Harvey, Sandy, Cascadia landslide and Elliott, 183 M for Jonas, and about 1 M for the New Madrid landslide. Events with direct damage of $8 M (Jonas) and $5.6 B (Cascadia landslide) produce the same order of rerouting cost. That looks like a floor, not a response. The same pattern appears with the full 0-90 day total: 3.7 B for Harvey but 0.35 B inside days 0-14, so the days 14-90 plateau (rate flat, not decaying) carries 90% of the passenger rerouting total. Freight does not show this (Harvey 89 M both ways).
Hypothesis: rerouting is "event solve minus a separate baseline re-solve of the same disrupted demand". Two iterative solves of a 51.7 M-trip passenger demand (87% delivered at iteration 15, 12.6% congestion isolation in the baseline) differ by solver gap, not by the hazard. The days 0-14 window hides part of this but does not remove it.
Decisive test: re-solve the baseline against itself (no hazard, same demand, same code) and report the "rerouting cost" it yields. If that is of order 300 M, the passenger rerouting numbers are noise and RQ1/RQ2 cannot use them.
Fix options: (a) subtract the self-difference as a noise floor; (b) compare against the Stage 1 baseline flows directly (event solve minus the Stage 1 solve of the full demand) and report the isolation separately; (c) run more iterations or a tighter gap on passenger (cost: hours per solve).

### 2. Freight vs passenger rerouting: not close in total, close in the wrong way
Verified: freight rerouting is 4x (Harvey) to 70x (Sandy, Elliott) smaller than passenger, so they are not equal. Per vehicle the picture reverses: 1.6 M trucks/day against 51.7 M passenger trips/day (32x), yet only 4x less rerouting cost in Harvey, so a truck's rerouting costs about 8x a passenger trip. That is in line with the inputs (VOT 37.2 vs 21.8 USD/h = 1.7x; fuel 0.602 vs 0.187 USD/mi = 3.2x; much longer hauls). So the freight multiplier is present; what is suspicious is that passenger is pinned at a floor (item 1), which makes the two look similar on the chart.
Also: isolation is NOT a flat $50. Traced 2026-11-28: the reported isolation cost is isolated vehicle-trips x value of time x 24 h per day, i.e. $523.2 per passenger vehicle-trip-day (car VOT 21.80) and $892.8 per truck-day (ogv VOT 37.20), confirmed against the day-0 rates in `results_long.csv` (rate / isolated flow = 523.2 and 892.8 in Harvey and Elliott). The $50 per trip column (`isolation_cost_usd`) is a second, unused valuation. So freight does carry a 1.7x multiplier on isolation, but it is a 24-hour time cost, not a workday or a driver trip. Isolation is 70-95% of every total, so this one assumption drives every bar. See assumption F11 and the next section.
To check: whether passenger VOT is applied per vehicle or per person (occupancy 1.52 in `cost_time`), and whether combined runs apply the PCE (2.0) to cost or only to capacity.

### 3. Units: B and M mixed
Verified: the figures print "$6.27 Bn" next to values like "$0.01 Bn", and the long table holds USD while the descriptive table and direct damage use $M. Event bars span five orders of magnitude (Jonas 8 M direct, Elliott 41 B). Fix: one unit per figure, chosen per panel (log axis or inset for the small events), and a table with all values in the same unit. Also the axis says 2023 but values are tagged `mixed(NHCCI-escalated)`; harmonise to one year before any figure leaves the group.

### 4. Elliott cost is dominated by one assumption
Verified: 22.5 M of 51.7 M passenger trips isolated on day 0 (43%), $41.3 B passenger isolation, from a hazard with $80.8 M direct damage. Passenger and combined runs agree ($41.28 B vs $41.30 B), so it is structural, not a combined-run artifact. Jonas shows the same shape on a smaller scale (1.87 M trips, $3.4 B isolation from $8.2 M direct).
Hypothesis: winter depth thresholds close links at snow or ice depths that real roads handle (plowed roads, treated surfaces), and the connector exemption does not help because the physical road network is cut. The "winter depth floor" sensitivity was held for exactly this. Elliott is the event that would make this paper's headline number, so it needs validation (which states, which road classes, which depth threshold, how many days) before it is shown.
Also: isolation duration. Isolation cost = isolated trips x VOT x 24 h x days; how many days a link stays closed in the recovery schedule is as important as how many trips are isolated. Report isolated trips and isolation-days next to the dollars.

### 4b. Isolation cost basis (owner wants it changed)
Verified chain: `scripts/4_rerouting_and_recovery_scenario_loop.py` (~line 1739) sets `isolation_cost = iso_flow * VOT[class] * 24` per day; flow is vehicle trips (no occupancy factor); `cost_time.vot_usd_per_hour` in `parameters/unified_parameters.json` gives car 21.80 and ogv 37.20 (the defaults in `src/resiflow/constants.py` are older, 18.50 and 32.50, and are overridden). Three valuations exist and only one is used: VOT x 24 (reported); $50 per trip-day (`isolation_usd_per_day`, written to `isolation_cost_usd`, reaches no reported number, flagged as an open research question since 2026-08-29); $280 per worker-day (`T00_model_constants_comparison.csv`, 35 USD/h x 8 h, BLS CES mean hourly earnings 2024, status VERIFY_EXACT, not wired).
Consequences: a passenger trip is charged 24 h at the personal VOT, which overstates a lost commute (work-based loss is about 8 h at a wage) and is a time cost for a person who may not be stranded; a truck is charged 24 h of driver VOT with no freight-specific element (no driver wage plus truck ownership cost per hour, no cargo delay, no detention).
Proposed basis (owner, 2026-11-28): passenger = average US worker hours per day x hourly earnings (T00 gives 8 h x $35 = $280 per worker-day; note 1 trip = 1 worker-trip in this OD, one direction); freight = hours of a long-haul truck trip x truck-plus-driver cost per hour (ATRI operational cost per hour, about $90-100/h in recent reports, to be sourced and cited; do not use from memory). Effect on totals: passenger isolation falls to about 54% ($280 vs $523 per trip-day); freight depends on the hours chosen (a 11 h driving day at ~$95/h is about $1,045 per truck-day, 17% above the current $893). Elliott passenger would move from $41.3 B to about $22 B; the ranking of events does not change, the passenger-to-freight ratio does. Needs the sourced hourly figures and the owner's choice of hours per day before any rerun. Isolation can be recomputed without reassignment: isolated flow and days are already saved per run, so a post-hoc recompute of totals is cheap.

### 5. Zero rerouting on earthquakes and thin landslide results
Verified: both earthquakes (403, 404) have direct damage ($1.1 B and $2.0 B) and exactly zero rerouting and isolation. 503 has $2.0 B direct damage and 147 trucks / 1,701 passenger trips isolated; 502 has $5.6 B direct and 16,770 isolated passenger trips.
Cause (earthquakes): assumption C9. Shaking sets each bridge's damage state to the argmax HAZUS state, which is usually "no damage", so Stage 4 finds zero disrupted candidates, even though the expected-damage cost is large. Direct damage is an expectation across states; disruption uses only the most likely state. These two numbers are inconsistent by construction.
Cause (landslides): the bridge-value max-over-pieces rule (C8) inflates direct damage 2.3-3.5x for local hazards, while disruption uses the same single-state rule. Direct damage in billions with disruption near zero is a mismatch that a reviewer will see in one glance.
Fix options: (a) draw damage states by sampling (Monte Carlo over HAZUS state probabilities, n runs) so disruption follows the same distribution as cost; (b) use an expected-capacity-loss approach; (c) report earthquakes as direct-only and say so on every figure. (a) or (b) changes the model and the code commit.

### 6. Combined vs solo freight: allocation, not an interaction effect
Verified: freight rerouting in the combined run is 15.3 M (304), 14.7 M (502), 7.7 M (601) vs solo 89.2, 97.0, 24.9 M; for 305 it is higher (8.7 vs 4.6). The RQ2 "alone vs together" figure therefore compares a solo solve with a pro-rata share of the network total. The 6x difference in Harvey is either real (PCE and shared capacity change routes) or an artifact of the allocation. Do not interpret the interaction panel until checked. Check: for the combined run, compute freight rerouting from freight-only path rows if the per-path file carries a class flag; otherwise note that combined cannot be split exactly.

### 7. Other definitions still open (from ENVELOPE_FIGURES.md)
- Trapezoid between snapshot days (0, 7, 14, 30, 60, 90) for totals. Isolation drops to zero by day 14 in most runs, so the trapezoid assumes linear recovery between snapshots; a step function would change isolation totals by up to 2x.
- Origin-state attribution for RQ3 by state; destination attribution is stored as a sensitivity only.
- Bridge rule C8, earthquake rule C9, dollar year, direct damage cannot be split by commodity.
- 12-15% of passenger demand is "congestion isolation" in the baseline itself (87.4% delivered at 15 iterations). Every passenger event number sits on top of that baseline gap.

## Fix plan (ordered)
| # | Item | Effort | Depends on | Decision |
|---|---|---|---|---|
| 1 | Baseline self-difference test for passenger rerouting (no hazard, same code) | 1 Hopper job, hours | none | Gate for everything passenger |
| 2 | Per-vehicle cost audit: VOT/fuel/occupancy/PCE applied in passenger, freight, combined; write a one-page table | 0.5 day, local read | none | none |
| 3 | Elliott and Jonas: map the closed links (state, class, depth), compare to real closure practice; run the winter depth floor sensitivity | 1-2 days | none | owner chooses the floor |
| 4 | Earthquake and landslide disruption: sampled or expected damage states instead of argmax; rerun 403, 404, 503, 502 (12 jobs) | 2 days dev + 12 jobs | owner decision on C8/C9 | changes code commit |
| 5 | Combined-run freight rerouting: check whether it can be computed exactly; otherwise drop the interaction panel's freight bar or flag it | 0.5 day | item 1 | none |
| 6 | Units and dollar year: single unit per figure, one dollar year, table in the same units | 0.5 day | none | none |
| 7a | Isolation cost basis (F11): source ATRI truck cost per hour and BLS worker hours and earnings; recompute isolation totals post hoc from saved flows | 0.5 day | owner picks hours per day | changes every total |
| 7 | Isolation duration: add isolated-trip-days next to dollars; confirm the recovery schedule per event | 0.5 day | none | none |
| 8 | Passenger baseline convergence (87.4% delivered): more iterations or tighter gap, rerun baseline and all passenger events | days of Hopper time | item 1 result | owner budget |
| 9 | Connector sensitivity (separate agent, see CONNECTOR_SENSITIVITY_AGENT_PROMPT.md) | bounded, 1 week | none | go/no-go gate in the prompt |

Do not push or merge `viz/envelope-panels` until items 1, 3 and 6 are done.

## Progress 2026-11-28: items 1, 3, 6

### Item 1: passenger rerouting plateau is a baseline-delivery artifact (diagnosed; fix proposed, not applied)
Script `scripts/diagnostics/rerouting_noise_probe.py`; Hopper jobs 4002154 and 4002160; output `rerouting_matched_passenger.csv` (copy in `results/viz/envelope_pull/` on the viz branch). For recovered days the event solve and the "baseline re-solve of the same disrupted demand" use the same graph and demand.
- Freight: per-OD costs identical to 1e-9 (Harvey day 14), so the freight solve is deterministic and freight rerouting is clean.
- Passenger Harvey day 14: event delivers 1,655,531 vehicles, baseline re-solve delivers 1,227,734 (74%) on the same ODs; "rerouting" of 44.2 M/day is the cost of the 427,796 extra vehicles. Sandy day 7 to 90: 2.507 M vs 2.043 M delivered. Cascadia landslide day 7 on: 0.995 M vs 0.801 M. Elliott day 7 on: 3.796 M vs 3.400 M. Jonas and the New Madrid landslide deliver equal flow and are clean.
- Matched-flow estimator (sum over ODs of min(flow_e, flow_b) x change in unit cost): at recovered days it is about zero (Harvey day 14 -0.4 M, Sandy -0.7 M, Cascadia landslide -0.1 M, Elliott -0.1 M per day) where the reported value is 13 to 44 M per day. Day 0 is mostly unaffected (flows equal), except 502 (38.4 M matched vs 52.2 M reported) and Elliott day 0 (49.3 vs 50.3 M).
- Effect on days 0 to 14 passenger rerouting (trapezoid, my arithmetic from the matched series, M USD): Harvey 350 -> about 166, Sandy 328 -> about 56, Cascadia landslide 322 -> about 133, Elliott 352 -> about 173, Jonas 183 -> 183 (unchanged), New Madrid landslide about 1. The near-constant 320 to 350 M was mostly the baseline under-delivering.
- Cause of the baseline shortfall: not investigated beyond the delivered flow. The baseline re-solve likely hits the iteration cap with congestion isolation (Stage 1 passenger baseline delivers 87.4% at iteration 15) while the event solve ends with all flow delivered. This is item 8 (passenger convergence).
- Not applied to the figures: combined runs (RQ1 totals, RQ2 interaction) need the same treatment on `odpfc_combined_*`, whose rows are PCE-weighted and mixed; the passenger-only series can be swapped in once the owner agrees.

### Item 3: Elliott and Jonas closures (profile only; sensitivity not yet run)
Script `scripts/diagnostics/winter_closure_profile.py`; job 4002170 (output `winter_closure_4002170.out` on Hopper).
- Elliott: 213,860 of 487,394 links (43.9%) carry a winter damage level (157,662 minor, 41,576 moderate, 11,358 extensive, 3,264 severe). Of these, 56,189 are motorway links (ramps) and 98,098 primary roads. Thresholds in the data: minor 0 to 102 mm snow depth, moderate 102 to 305 mm, extensive 305 to 457 mm, severe over 457 mm (up to 2,508 mm). Only 81 links carry `winter_peak_closure_flag`. No link has zero capacity in the saved Stage 2 table, so the day-0 isolation of 22.5 M trips comes from Stage 4 treatment of the damage levels, not a capacity of zero here (not yet traced).
- Jonas: 11,846 links (2.4%), 8,640 in VA and 2,109 in WV; 2,810 severe (depth over 457 mm up to 781 mm). 22 flagged closures.
- Depth vs rate: `T19_winter_speed_closure_crosswalk.csv` states that its depth-to-speed and closure mapping is a crosswalk, not a sourced curve, because every empirical study predicts loss from precipitation rate or pavement state, never accumulated depth. That is the most likely origin of the Elliott result. Next: trace which damage levels Stage 4 closes on day 0, list the most-isolated origin counties, and run the winter depth-floor sensitivity (owner picks the floor).

### Item 6: units and dollar year (done in the figures)
All envelope figures now use millions of dollars with thousands separators. Axis label is "Millions of dollars (mixed price years)": the old "2023" label was wrong. Components: direct damage is escalated by NHCCI to the latest quarter (2026 Q1 in `NHCCI_20260922.csv`); travel time and fuel use USDOT and EIA values whose edition is still unpinned (T00 `ADOPT_PENDING_EDITION_PIN`, years about 2022 to 2024); the new isolation wage is 2025. A single price year needs the VOT edition pinned and a CPI path chosen; not done.
