# Prompt: source the isolation cost basis (2026-11-28)

Status of the search in the repo (done 2026-11-28, no sourced truck-hour or driver-cost number exists in any `T<>` table):
- `parameters/tables/T00_model_constants_comparison.csv` row `isolation_loss_passenger`: 280 USD/worker-day = 35 USD/h x 8 h, BLS CES mean hourly earnings about 35 USD (2024), status VERIFY_EXACT.
- Same file, row `isolation_loss_freight`: method "FAF5 value/ton x payload x daily share", status METHOD_DECISION_ADVISOR. No number.
- `parameters/tables/T05` ATRI non-fuel cost was ARCHIVED_REJECTED (double-counts truck capital against the USDOT truck value of time).
- `results/viz/FAF5_SCTGG5_USD_PER_TON.md` (untabled): truck cargo value, 2022 USD/ton by sctgG5: 804 / 28 / 502 / 1183 / 3736. Payload tons in T29 (17.11 to 22.88 per group, 19.39 overall).
- `docs/PARAMETER_AUDIT_CHECKLIST.md` #7 names an ATRI truck cost per hour range "65 / 85 / 115" and says the holding rate is still missing. That range has no source in the repo.
- Currently applied (stage 4): isolation = isolated vehicle-trips x VOT x 24 h: car 523.2 and truck 892.8 USD per day (register F11).

Copy everything below into a research agent with web access.

---

Task: find sourced, citable values for the daily cost of an isolated trip in a US freight and commuter resilience model. Return a table with value, unit, year, exact source (title, edition, table or page, URL) and your confidence. Do not use numbers from memory: if you cannot open the source, say so and leave the cell empty.

1. **Passenger:** hours worked per day by a US worker and average hourly earnings. Candidates: BLS American Time Use Survey (hours worked on days worked, employed persons), BLS CES average hourly earnings of all private employees (latest annual), and the fully loaded labour cost (BLS ECEC) as an alternative. Output: hours per worker-day, USD per hour, USD per worker-day, with the year. The repo's current candidate is 8 h x 35 USD/h = 280 USD; confirm or correct it.
2. **Freight, truck-and-driver cost per hour:** ATRI "An Analysis of the Operational Costs of Trucking" (latest edition, the 2026 update is cited in `T29_payload_conversion_factors.csv`). Report total marginal cost per hour, split into driver wages and benefits versus vehicle and other costs (fuel, repair, insurance, truck payments, tolls, permits). Note the model already charges fuel per mile in reroute cost and driver time at the USDOT truck value of time (37.20 USD/h), so state which ATRI components would double count and which do not.
3. **Freight, hours per isolated truck-day:** FMCSA hours-of-service limits (11 h driving, 14 h on-duty) and the average long-haul driving or on-duty hours per day from ATRI or FHWA. Give the hours a stranded long-haul truck loses per day.
4. **Freight, cargo delay (optional second component):** a holding or inventory-delay rate for freight (percent of cargo value per day), from USDOT BCA guidance or the freight appendix, and the resulting USD per truck-day using the 2022 truck cargo values above and the T29 payload. Report separately from the driver-and-truck cost so the model can add or omit it.
5. Recommend one passenger value and one freight value (with a low and high for sensitivity) and say which components overlap with the existing time-cost and fuel terms.

Deliver the result as a CSV in the format of `parameters/tables/T00_model_constants_comparison.csv` plus a short note. Do not edit the model or run anything.

## Result of the first research pass (pasted by the owner 2026-11-28, checked against primary pages)
Verified by fetching the pages: BLS ATUS 2025 Table 4 hours worked (7.66 all days, 8.02 weekdays, 8.07 full-time, 8.45 full-time weekdays, 5.36 part-time) and the ATRI 2026 press release ($2.336/mile total, $1.854/mile non-fuel, 2025 costs, published 2026-07-15). Not verified: BLS hourly earnings 36.48 and 46.15 USD (pasted, not fetched), any ATRI per-hour figure (not on the press release; the 106.69 and 84.68 USD/h figures are secondary), a carrying rate, observed long-haul driving hours. The pasted freight scenarios (8, 10, 11 h x 37.20 USD/h = 297.60, 372.00, 409.20) keep the truck VOT and vary hours, so they are scenarios, not measured costs. Open question from the paste: does an isolated FAF truck-trip represent an immobilized truck or a shipment that never departed?

Effect on isolation totals if the scenarios were adopted (rate ratio against the current 523.2 and 892.8): passenger 292 / 523.2 = 0.56; freight 0.33 / 0.42 / 0.46. Elliott passenger 41.3 B to about 23.0 B; Elliott freight 2.84 B to about 1.18 B (10 h); Harvey passenger 5.92 B to 3.30 B; Harvey freight 283 M to about 118 M. Totals scale linearly, so the commodity and state splits scale the same way. The earlier 1,045 USD per truck-day estimate used an ATRI hourly cost that is not sourced; with VOT held at 37.20 freight falls instead of rising.
