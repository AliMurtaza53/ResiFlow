# Prompt for the connector sensitivity agent (2026-11-28)

Copy everything below the line into a new agent session. It is a bounded mandate: scope, budget, decision gate, stop-and-report.

---

You are looking at one question in the ResiFlow repo (`c:\Users\akothaw\Desktop\ResiFlow`, integration branch `feature/anaheim-assignment-diagnostics`): **do centroid-connector choices change the results enough to justify building a multi-connector (network B) pilot, or can the frozen single-connector network A stand?** Deliver a go / no-go recommendation with evidence. Do not build the full pilot unless the gate below says go.

## Read first (in this order)
1. `AGENTS.md` (ledger and rules). Add your row to the ledger on the integration branch first, before branching. Grep the repo and `git log --all` for existing work before writing any new file (the ledger exists because of two duplicate-work incidents).
2. `docs/handoffs/FINAL_HAZARD_ENVELOPE.md` (network A definition, frozen inputs, held sensitivities).
3. `docs/handoffs/PAX_STRUCTURAL_ISOLATION_TRACE.md` (the Clark County 55804 orphan stub and the split-OD fix).
4. `notes/perf_findings/CONNECTOR_EXIT_SENSITIVITY.md` and `notes/perf_findings/FAF_CENTROIDS_AND_DISAGGREGATION_AUDIT.md` (what is already known: 294 multi-connector centroids, median 89% of trips on one connector, about 24 centroids where speed matters).
5. `docs/handoffs/CONNECTOR_LOADING_TEST1_CODEX_SPEC.md` and commits `f7bb5a6`, `482fd9c` ("Record controlled exemption reruns and multi-connector validation plan"), `6633589` (centroid connectors exempted from physical hazard exposure). The multi-connector validation plan is already written; start from it, do not rewrite it.
6. `docs/handoffs/ENVELOPE_CRITIQUE_AND_FIX_PLAN.md` (current result problems; connector work must not be confused with them). Read its "Progress 2026-11-28" section: the reported passenger rerouting plateau is an artifact (the passenger baseline re-solve delivers only about 87% of the event solve's flow, so the difference prices extra vehicles, not rerouting). Reported passenger rerouting is therefore not usable as a noise floor. Freight solves are deterministic and clean. For passenger, use the matched-flow estimator in `scripts/diagnostics/rerouting_noise_probe.py`.

## What network A is
Official FAF5 Class 50 connectors (3,795), C+S+G freight OD (11.2 M pairs), passenger split OD (962,743 pairs), Clark County guard, virtual-link exemption (connectors never take hazard damage). Frozen inputs: Hopper `/home/akothaw/frozen_inputs_networkA_20261123/` (sha in `SHA256SUMS`), code `a9ce7b3`. Every run must log `initial number of edges in the network: 487237` and `Initial isolated flows: 0.0`. Do not edit the frozen inputs.

## The question, split into testable parts
1. **Exposure:** in the eight envelope events (Harvey 304, Sandy 305, NM quake 403, Cascadia quake 404, NM landslide 503, Cascadia landslide 502, Jonas 601, Elliott 603), which counties lose all their physical road access, and how much demand originates or ends in them? The connector exemption means connector links never fail, so a county with one connector can be cut only through its road ends. Count affected demand by county with one vs several connector road ends.
2. **Routing:** on a cheap existing event (Harvey freight, 1:17 baseline wall) compare network A against a variant where the 257 multi-connector county centroids spread demand over all their connector ends (the split OD builder `prepare_passenger_od_variants.py --network-links` already does this for passenger). Report change in isolated flow, rerouting cost, and which counties drive the difference. Measure freight rerouting directly; measure passenger rerouting with the matched-flow estimator, not the reported event-minus-baseline value.
3. **Size of the effect against the other uncertainties:** compare the connector effect with the PCE 1.5/2.5 sensitivity and the open model issues listed in the critique doc. There is no usable passenger noise floor until the baseline convergence problem (plan item 8 in the critique doc) is fixed; say so, and bound the connector effect against the PCE spread and the matched-flow estimate instead.

## Budget and rules
- Budget: 1 week of agent work, at most 6 Hopper jobs (profile each per stage: wall, RSS, CPU efficiency; helper in `experiments/common`). Slurm limits cannot be raised; bigmem nodes only; run pandas analysis via sbatch with `LD_LIBRARY_PATH=/scratch/akothaw/conda_envs/nird/lib` (login node cannot import pandas).
- Use the connector-network switch `RESIFLOW_FAF5_CONNECTOR_NETWORK`; verify the 487,237-edge log line in every run.
- Report damage once per link (`resiflow.damage_aggregation.total_direct_damage_musd`; Harvey anchor $1,468.9 M), never raw row sums.
- Passenger demand is home-to-work, one direction. State any demand scaling before running.
- New branch off the integration branch, short-lived, one worktree. Commit messages end with your own co-author line. **Do not push or merge without the owner.**
- Lead any report with goal, method and prior knowledge before tables. State every question to the owner with full context (no "question 3").

## Decision gate (stop and report here)
Recommend **go** (build the multi-connector pilot B) only if at least one of these holds:
- the connector variant changes any event's isolated flow or rerouting cost by more than 10% in Harvey freight and passenger, **or**
- more than 1% of a case's demand sits in counties where single-connector choice decides whether the county is reachable in at least one event, **or**
- the effect exceeds the PCE 1.5/2.5 spread, measured on freight and on the matched-flow passenger estimate.
Otherwise recommend **no-go** and list what to cite in the paper (frozen network A is adequate; the tested bound on the effect).
Deliverables: a handoff doc `docs/handoffs/CONNECTOR_SENSITIVITY_RESULT.md` with the recommendation, a table of effects by event and class, the county list, job ids and wall/RSS/CPU numbers, and the open risks. Then stop.
