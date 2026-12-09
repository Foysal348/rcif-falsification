"""Robustness extension: run one (setting, seed) job.

Usage:  python scripts/run_extended.py <SETTING> <SEED> <RUNS>
  SETTING  rlp      Table 1, Random LP column           (config table1_random_lp)
           sp_c0.1  Table 3, shortest path, beta = 0.1  (table2_sp_corruption sweep)
           sp_c0.3  Table 3, shortest path, beta = 0.3
           sp_c0.5  Table 3, shortest path, beta = 0.5
           sp       Table 1, Shortest Path column       (table1_shortest_path)
  RUNS     comma list from AS_SHIPPED, V1..V6 (see scripts/variants.py)
Env vars: RCIF_REPO (default ./external/RCIF), PYEPO_MODE (shim|real, default shim)
Output: results/extended_raw/<SETTING>_<SEED>.csv  (setting, run, seed, method, regret)
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPO = os.environ.get("RCIF_REPO", os.path.join(ROOT, "external", "RCIF"))
setting, seed, runs = sys.argv[1], int(sys.argv[2]), sys.argv[3].split(",")

if os.environ.get("PYEPO_MODE", "shim") == "shim":
    sys.path.insert(0, os.path.join(HERE, "shim_pyepo"))
try:
    import torch  # noqa: F401
except ImportError:
    sys.path.insert(0, os.path.join(HERE, "shim_torch"))
sys.path.insert(0, REPO)
sys.path.insert(0, HERE)

import pandas as pd  # noqa: E402
from rcif.configs import PAPER_CONFIGS  # noqa: E402
from rcif.experiment import default_methods, run_experiment  # noqa: E402
from variants import variant_methods  # noqa: E402


def get_config(name):
    if name == "rlp":
        return PAPER_CONFIGS["table1_random_lp"]
    if name == "sp":
        return PAPER_CONFIGS["table1_shortest_path"]
    if name.startswith("sp_c"):
        rate = float(name[4:])
        for _, cfg in PAPER_CONFIGS["table2_sp_corruption"].expand():
            if abs(cfg.corruption_rate - rate) < 1e-12:
                return cfg
    raise ValueError(f"unknown setting {name!r}")


cfg = get_config(setting)
shipped = default_methods(cfg, additional=True)
methods = {"AS_SHIPPED": {k: shipped[k] for k in
                          ["Iterative Exp. Directed", "SPO Influence Weight", "Unweighted"]}}
methods.update(variant_methods())

outdir = os.path.join(ROOT, "results", "extended_raw")
os.makedirs(outdir, exist_ok=True)
rows = []
for r in runs:
    t0 = time.time()
    df = run_experiment(cfg, seeds=[seed], methods=methods[r], verbose=False)
    df.insert(0, "run", r)
    df.insert(0, "setting", setting)
    rows.append(df[["setting", "run", "seed", "method", "regret"]])
    print(f"{setting} seed {seed} {r} {time.time() - t0:.1f}s", flush=True)

tmp = os.path.join(outdir, f"{setting}_{seed}.csv.tmp")
pd.concat(rows).to_csv(tmp, index=False, float_format="%.12g")
os.replace(tmp, os.path.join(outdir, f"{setting}_{seed}.csv"))
