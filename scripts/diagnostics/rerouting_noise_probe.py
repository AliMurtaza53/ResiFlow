"""Is the passenger rerouting plateau real or a solver artifact? (critique item 1, 2026-11-28)

For a recovered day (network back to baseline, no isolation) the event solve and the 'baseline re-solve of the same disrupted
demand' use the same graph and demand, so per-OD cost should match. This reads the two odpfc files of a run/day and reports
totals, path counts and the per-OD cost difference, to show whether the plateau comes from a few ODs or from a diffuse
difference in how the two solves converged. Read-only; no model code.
usage: python rerouting_noise_probe.py [--csv out.csv] finalA_passenger_304:304:14 ...   (run:event:day)

Finding 2026-11-28: in passenger runs the baseline re-solve can deliver less flow than the event solve for the same ODs
(Harvey day 14: 1.228 M vs 1.656 M), so 'event minus baseline' prices the extra delivered vehicles, not rerouting. The CSV adds
a matched-flow estimator: sum over ODs of min(flow_e, flow_b) x (cost_e/flow_e - cost_b/flow_b), i.e. unit-cost change on the
flow both solves delivered, plus the flow each solve delivered that the other did not.
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq

R = Path("/scratch/akothaw/multimodal_hazard_data/results/rerouting_analysis")
KEYS = ["origin_node", "destination_node"]

def od_table(p):
    sch = pq.read_schema(p).names
    cols = KEYS + [c for c in ("flow", "operating_cost_per_flow", "time_cost_per_flow", "toll_cost_per_flow") if c in sch]
    d = pq.read_table(p, columns=cols).to_pandas()
    d["cost"] = d.flow * (d.operating_cost_per_flow + d.time_cost_per_flow + d.toll_cost_per_flow)
    n_rows = len(d)
    g = d.groupby(KEYS, as_index=False).agg(flow=("flow", "sum"), cost=("cost", "sum"), n_paths=("flow", "size"))
    return g, n_rows, sch

args = sys.argv[1:]
csv_out = None
if args and args[0] == '--csv':
    csv_out, args = args[1], args[2:]
recs = []
for arg in args:
    run, ev, day = arg.split(":")
    d = R / run / ev / "1"
    pe, pb = d / f"odpfc_passenger_s1_day{day}.pq", d / f"odpfc_passenger_s1_day{day}_baseline.pq"
    if not pe.exists():
        pe, pb = d / f"odpfc_freight_s1_day{day}.pq", d / f"odpfc_freight_s1_day{day}_baseline.pq"
    e, ne, sch = od_table(pe); b, nb, _ = od_table(pb)
    print(f"== {arg}  columns={sch}")
    print(f"event rows {ne:,} ODs {len(e):,} flow {e.flow.sum():,.1f} cost {e.cost.sum():,.0f} paths/OD {ne/len(e):.3f}")
    print(f"base  rows {nb:,} ODs {len(b):,} flow {b.flow.sum():,.1f} cost {b.cost.sum():,.0f} paths/OD {nb/len(b):.3f}")
    j = e.merge(b, on=KEYS, how="outer", suffixes=("_e", "_b"), indicator=True)
    print("ODs only in event", int((j._merge == "left_only").sum()), "only in baseline", int((j._merge == "right_only").sum()))
    jj = j[j._merge == "both"].copy()
    jj["dc"] = jj.cost_e - jj.cost_b
    jj["df"] = jj.flow_e - jj.flow_b
    print(f"both {len(jj):,}: sum(cost_e-cost_b) {jj.dc.sum():,.0f}  sum|dc| {jj.dc.abs().sum():,.0f}  sum(flow diff) {jj.df.sum():,.3f}")
    print(f"share ODs |dc|<1e-6: {(jj.dc.abs() < 1e-6).mean():.4f}; same path count: {(jj.n_paths_e == jj.n_paths_b).mean():.4f}")
    jj = jj.sort_values("dc", key=np.abs, ascending=False)
    top = jj.dc.abs().cumsum() / max(jj.dc.abs().sum(), 1e-12)
    for k in (10, 1000, 100000):
        if len(top) >= k: print(f"  top {k:,} ODs carry {top.iloc[k-1]:.3f} of sum|dc|")
    with np.errstate(divide="ignore", invalid="ignore"):
        ue, ub = jj.cost_e / jj.flow_e, jj.cost_b / jj.flow_b
    ok = (jj.flow_e > 0) & (jj.flow_b > 0)
    common = np.minimum(jj.flow_e, jj.flow_b)
    matched = float((common[ok] * (ue[ok] - ub[ok])).sum())
    recs.append(dict(run=run, event=ev, day=int(day), flow_event=e.flow.sum(), flow_base=b.flow.sum(),
                     cost_event=e.cost.sum(), cost_base=b.cost.sum(), reported_diff=float(jj.dc.sum()), matched_diff=matched,
                     delivered_only_event=float((jj.flow_e - common).sum()), delivered_only_base=float((jj.flow_b - common).sum()),
                     frac_ods_same_cost=float((jj.dc.abs() < 1e-6).mean())))
    print(f"  matched-flow rerouting diff {matched:,.0f} (reported {jj.dc.sum():,.0f})", flush=True)
    print("  worst 3:", jj.head(3)[KEYS + ["flow_e", "flow_b", "cost_e", "cost_b", "n_paths_e", "n_paths_b"]].to_dict("records"))

if csv_out:
    pd.DataFrame(recs).to_csv(csv_out, index=False)
    print("wrote", csv_out)
