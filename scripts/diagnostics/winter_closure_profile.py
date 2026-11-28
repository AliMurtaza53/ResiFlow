"""Which links does a winter-storm event close on day 0, and where? (critique item 3, 2026-11-28)

Read-only on <variant>/<ev>/links/road_links_1.gpq (Stage 2 output). Prints the schema, then for links with
damage_level_max != 'no': counts and length by state, road class, damage level and hazard-intensity quantiles, so the
closure thresholds can be compared with real closure practice. No model code.
usage: python winter_closure_profile.py finalA_freight_603:603 finalA_freight_601:601 [--out dir]
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq

R = Path("/scratch/akothaw/multimodal_hazard_data/results/disruption_analysis")
args = [a for a in sys.argv[1:] if not a.startswith("--")]
out = Path(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else None
if out: args = [a for a in args if a != str(out)]
for arg in args:
    run, ev = arg.split(":")
    p = R / run / ev / "links" / "road_links_1.gpq"
    names = [n for n in pq.read_schema(p).names if n != "geometry"]
    print(f"== {arg}\ncolumns: {names}")
    d = pq.read_table(p, columns=names).to_pandas()
    print("rows", len(d))
    lvl = d["damage_level_max"].astype(str)
    print("damage_level_max counts:", lvl.value_counts().to_dict())
    dm = d[lvl != "no"].copy()
    print("damaged links:", len(dm), f"({len(dm)/len(d):.4f} of links)")
    ln = next((c for c in ("length_mi", "length_m", "length", "LENGTH", "Length") if c in dm), None)
    for col in ("STATE", "road_label", "road_classification", "hpms_fclass", "FCLASS", "fclass", "facility_type", "urban"):
        if col in dm:
            g = dm.groupby(col, dropna=False).agg(n=("damage_level_max", "size"), **({"len": (ln, "sum")} if ln else {}))
            print(f"-- by {col} (top 15):\n{g.sort_values('n', ascending=False).head(15).to_string()}")
    num = [c for c in dm.columns if c not in ("e_id", "from_id", "to_id") and pd.api.types.is_numeric_dtype(dm[c]) and not pd.api.types.is_bool_dtype(dm[c])
           and any(k in c.lower() for k in ("depth", "snow", "_mm", "rate", "hazard", "intens", "speed", "capac", "factor", "frac", "day_open", "clearance"))]
    for flag in ("winter_peak_closure_flag", "clearance_excluded"):
        if flag in d:
            print(f"-- {flag}: all links {d[flag].value_counts(dropna=False).to_dict()}; among damaged {dm[flag].value_counts(dropna=False).to_dict()}")
    if "current_capacity" in d and "free_flow_speeds" in d:
        print("-- links with current_capacity == 0 (closed on day 0):", int((d.current_capacity == 0).sum()), "of", len(d))
        zc = d[d.current_capacity == 0]
        for col in ("STATE", "road_classification", "hpms_fclass"):
            if col in zc: print(f"   closed by {col}:", zc[col].value_counts().head(10).to_dict())
    if "day_open" in d:
        print("-- day_open among damaged (quantiles):", dm["day_open"].astype(float).quantile([.05, .25, .5, .75, .95, 1]).round(2).to_dict())
        print("-- day_open value counts among all links (top 8):", d["day_open"].value_counts(dropna=False).head(8).to_dict())
    if "damage_level_winter_storm" in d:
        g = d.groupby("damage_level_winter_storm", dropna=False).agg(n=("e_id", "size"), mm_min=("winter_storm_mm", "min"), mm_med=("winter_storm_mm", "median"), mm_max=("winter_storm_mm", "max"))
        print("-- snow depth (mm) by winter damage level:\n" + g.to_string())
    if num:
        print("-- numeric hazard/speed/capacity columns among damaged links (quantiles 5/25/50/75/95/max):")
        print(dm[num].astype("float64").quantile([.05, .25, .5, .75, .95, 1]).round(3).T.to_string())
    if out:
        out.mkdir(parents=True, exist_ok=True)
        dm.drop(columns=[c for c in dm.columns if c == "geometry"], errors="ignore").to_csv(out / f"damaged_links_{run}_{ev}.csv", index=False)
