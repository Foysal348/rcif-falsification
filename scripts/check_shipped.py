"""Compare the reproduced AS_SHIPPED regrets with the authors' shipped raw CSV (seeds 0-49).

Usage: python scripts/check_shipped.py
Reads results/raw_regret.csv and $RCIF_REPO/results/table2_sp_corruption__corruption_rate_0.2_raw.csv
Writes results/shipped_match.csv: max |reproduced - shipped| per environment and method.
"""
import os

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.environ.get("RCIF_REPO", os.path.join(ROOT, "external", "RCIF"))
ours = pd.read_csv(os.path.join(ROOT, "results", "raw_regret.csv"))
ours = ours[ours.run == "AS_SHIPPED"]
ship = pd.read_csv(os.path.join(REPO, "results", "table2_sp_corruption__corruption_rate_0.2_raw.csv"))

m = ours.merge(ship, on=["seed", "method"], suffixes=("_ours", "_shipped"))
m["abs_diff"] = (m.regret_ours - m.regret_shipped).abs()
res = (m.groupby(["env", "method"])
        .agg(seeds_compared=("seed", "nunique"), max_abs_diff=("abs_diff", "max"))
        .reset_index())
res["reproduces_shipped"] = res.max_abs_diff < 1e-9
res.to_csv(os.path.join(ROOT, "results", "shipped_match.csv"), index=False)
print(res.to_string(index=False))
