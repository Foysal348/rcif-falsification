"""Run one (environment, seed) job: AS_SHIPPED plus variants V1-V3 on Table 1 Shortest Path.

Usage:  python scripts/run_seed.py <ENV_LABEL> <SEED> [RUNS]
  ENV_LABEL  free-text label stored in the CSV (this study uses E13 = gurobipy 13.0.4, E14 = 14.0.0)
  RUNS       comma list, default AS_SHIPPED,V1,V2,V3
Env vars:
  RCIF_REPO   path to the authors' repo at commit 3b80d92 (default: ./external/RCIF)
  PYEPO_MODE  "shim" (default; verbatim pyepo 1.1.1 code in scripts/shim_pyepo) or "real"
Output: results/raw/<ENV_LABEL>_<SEED>.csv  (env, run, seed, method, regret)
The authors' repository is never modified; variants live in scripts/variants.py.
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPO = os.environ.get("RCIF_REPO", os.path.join(ROOT, "external", "RCIF"))
env, seed = sys.argv[1], int(sys.argv[2])
runs = sys.argv[3].split(",") if len(sys.argv) > 3 else ["AS_SHIPPED", "V1", "V2", "V3"]

if os.environ.get("PYEPO_MODE", "shim") == "shim":
    sys.path.insert(0, os.path.join(HERE, "shim_pyepo"))
try:
    import torch  # noqa: F401  (only needed for import; the linear model never calls it)
except ImportError:
    sys.path.insert(0, os.path.join(HERE, "shim_torch"))
sys.path.insert(0, REPO)
sys.path.insert(0, HERE)

import pandas as pd  # noqa: E402
from rcif.configs import PAPER_CONFIGS  # noqa: E402
from rcif.experiment import default_methods, run_experiment  # noqa: E402
from variants import variant_methods  # noqa: E402

cfg = PAPER_CONFIGS["table1_shortest_path"]
shipped = default_methods(cfg, additional=True)
methods = {"AS_SHIPPED": {k: shipped[k] for k in
                          ["Iterative Exp. Directed", "SPO Influence Weight", "Unweighted"]}}
methods.update(variant_methods())

outdir = os.path.join(ROOT, "results", "raw")
os.makedirs(outdir, exist_ok=True)
rows = []
for r in runs:
    t0 = time.time()
    df = run_experiment(cfg, seeds=[seed], methods=methods[r], verbose=False)
    if df.regret.isna().any():
        print("NaN regret", env, r, seed, file=sys.stderr)
    df.insert(0, "run", r)
    df.insert(0, "env", env)
    rows.append(df[["env", "run", "seed", "method", "regret"]])
    print(f"{env} seed {seed} {r} {time.time() - t0:.1f}s", flush=True)

tmp = os.path.join(outdir, f"{env}_{seed}.csv.tmp")
pd.concat(rows).to_csv(tmp, index=False, float_format="%.12g")
os.replace(tmp, os.path.join(outdir, f"{env}_{seed}.csv"))
