"""Show the problem in arXiv 2611.02086 (RCIF), Table 1 Shortest Path, in a few minutes on a CPU.

The paper (p. 8) says every method that uses training data folds in the clean validation set with
"the maximum weight given to any training point". The authors' code does this for RCIF only
(rcif/methods.py:53, w.max()) and gives the SPO Influence Weight baseline weight 1.0 (methods.py:75).

This script:
  1. clones the authors' code at commit 3b80d92 (unmodified) into external/RCIF if it is missing;
  2. runs a few seeds live, as shipped and under the paper's stated protocol (V2), and checks the
     as-shipped numbers against the authors' own shipped CSV (they should match to ~1e-12);
  3. prints the full 200-seed statistics from results/raw_regret.csv (produced by scripts/run_all.sh).

Usage:  python falsify/show_bug.py [N_SEEDS]      (default 3 live seeds; about 1 minute per seed)
Needs:  pip install -r requirements.txt   (gurobipy 13.0.4; the free pip licence is enough)
"""
import os
import subprocess
import sys

import numpy as np
import pandas as pd
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.environ.get("RCIF_REPO", os.path.join(ROOT, "external", "RCIF"))
URL = "https://github.com/william-zhang64/Reduced-Cost-Influence-Functions"
R, S, U = "Iterative Exp. Directed", "SPO Influence Weight", "Unweighted"
n_live = int(sys.argv[1]) if len(sys.argv) > 1 else 3

# 1. The authors' code, unmodified
if not os.path.isdir(os.path.join(REPO, "rcif")):
    subprocess.run(["git", "clone", "-q", URL, REPO], check=True)
    subprocess.run(["git", "-C", REPO, "checkout", "-q", "3b80d92"], check=True)

# 2. Live runs
print(f"== Live run: seeds 0..{n_live - 1}, Table 1 Shortest Path ==")
env = dict(os.environ, RCIF_REPO=REPO)
for s in range(n_live):
    subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "run_seed.py"), "LIVE", str(s), "AS_SHIPPED,V2"],
                   check=True, env=env, cwd=ROOT)
live = pd.concat(pd.read_csv(os.path.join(ROOT, "results", "raw", f"LIVE_{s}.csv")) for s in range(n_live))
shipped = pd.read_csv(os.path.join(REPO, "results", "table2_sp_corruption__corruption_rate_0.2_raw.csv"))
shipped = shipped.rename(columns=str.lower).pivot(index="seed", columns="method", values="regret")
a = live[live.run == "AS_SHIPPED"].pivot(index="seed", columns="method", values="regret")
v = live[live.run == "V2"].pivot(index="seed", columns="method", values="regret")
print(f"max |as shipped - authors' shipped CSV| = {np.abs(a[[R, S, U]].values - shipped.loc[a.index, [R, S, U]].values).max():.1e}")
print(f"{'seed':>4} {'RCIF':>8} {'SPO as shipped (w=1)':>21} {'SPO stated protocol (w=max)':>28}")
for s in a.index:
    print(f"{s:>4} {a.loc[s, R]:8.4f} {a.loc[s, S]:21.4f} {v.loc[s, S]:28.4f}")
print("RCIF is identical in both runs; only SPO's validation weight changes.\n")

# 3. Full study, 200 seeds
d = pd.read_csv(os.path.join(ROOT, "results", "raw_regret.csv"))
d = d[d.env == "E13"]
print("== Full study (results/raw_regret.csv, gurobipy 13.0.4) ==")
print("Paper, Table 1 SP: RCIF 0.9437 vs SPO 0.9560 (gap 0.0123), 'paired p < 0.048 for all methods'")
for run, label in [("AS_SHIPPED", "as shipped        "), ("V2", "paper's protocol  ")]:
    for lo, hi in [(0, 99), (0, 199)]:
        p = d[(d.run == run) & d.seed.between(lo, hi)].pivot(index="seed", columns="method", values="regret")
        gap = p[S] - p[R]
        ci = stats.ttest_rel(p[S], p[R]).confidence_interval()
        print(f"{label} seeds {lo}-{hi}: RCIF {p[R].mean():.4f}  SPO {p[S].mean():.4f}  "
              f"gap {gap.mean():+.4f} [95% CI {ci.low:+.4f}, {ci.high:+.4f}]  Wilcoxon p = {stats.wilcoxon(p[S], p[R]).pvalue:.4f}")
print("\nUnder the paper's own protocol the RCIF advantage over SPO Influence Weight is not significant,")
print("and the 95% CI upper bound is below the gap the paper reports. See REPORT.md.")
