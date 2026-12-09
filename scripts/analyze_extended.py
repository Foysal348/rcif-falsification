"""Merge the Kaggle robustness outputs, check them against the shipped results, and compute statistics.

Usage: python scripts/analyze_extended.py <authors_repo>/results
Reads  results/_kaggle_ext/*/extended*.csv (not committed) and results/raw_regret.csv
Writes results/extended_raw.csv and results/extended_summary.csv

d = regret(SPO Influence Weight) - regret(RCIF), so d > 0 means RCIF is better (same as REPORT.md 3.2).
Holm adjustment is applied over every Wilcoxon p-value in the summary.
"""
import glob
import sys

import numpy as np
import pandas as pd
from scipy import stats

SHIP = {"rlp": "table1_random_lp_raw.csv",
        "sp_c0.1": "table2_sp_corruption__corruption_rate_0.1_raw.csv",
        "sp_c0.3": "table2_sp_corruption__corruption_rate_0.3_raw.csv",
        "sp_c0.5": "table2_sp_corruption__corruption_rate_0.5_raw.csv"}
R, S, U = "Iterative Exp. Directed", "SPO Influence Weight", "Unweighted"
shipdir = sys.argv[1]

df = pd.concat([pd.read_csv(f) for f in glob.glob("results/_kaggle_ext/*/extended*.csv")])
df = df.drop_duplicates(["setting", "run", "seed", "method"]).sort_values(["setting", "run", "seed", "method"])
df.to_csv("results/extended_raw.csv", index=False, float_format="%.12g")

e13 = pd.read_csv("results/raw_regret.csv")
e13 = e13[(e13.env == "E13") & (e13.run == "AS_SHIPPED")].pivot(index="seed", columns="method", values="regret")


def shipped(setting, run):
    if run == "V4":  # V4's RCIF must equal the shipped RCIF (from my E13 run, seeds 0-199)
        return e13, [R]
    if run == "AS_SHIPPED":
        sh = pd.read_csv(f"{shipdir}/{SHIP[setting]}").rename(columns=str.lower)
        return sh.pivot(index="seed", columns="method", values="regret"), [R, S, U]
    return None, None


rows = []
for (st, run), g in df.groupby(["setting", "run"]):
    full = g.pivot(index="seed", columns="method", values="regret")
    sh, cols = shipped(st, run)
    shipdiff = np.nan
    if sh is not None:
        c = full.index.intersection(sh.index)
        shipdiff = float(np.abs(full.loc[c, cols].values - sh.loc[c, cols].values).max())
    ranges = [(full.index.min(), full.index.max())]
    if full.index.min() == 0 and full.index.max() == 199:
        ranges = [(0, 99), (100, 199), (0, 199)]
    for lo, hi in ranges:
        p = full.loc[lo:hi]
        d = p[S] - p[R]
        ci = stats.ttest_rel(p[S], p[R]).confidence_interval()
        tost = max(stats.ttest_1samp(d, -0.015, alternative="greater").pvalue,
                   stats.ttest_1samp(d, 0.015, alternative="less").pvalue)
        rows.append(dict(setting=st, run=run, seeds=f"{lo}-{hi}", n=len(p), rcif=p[R].mean(), spo=p[S].mean(),
                         unweighted=p[U].mean() if U in p else np.nan, d=d.mean(), ci_lo=ci.low, ci_hi=ci.high,
                         p_wilcoxon=stats.wilcoxon(p[S], p[R]).pvalue, p_tost=tost, max_abs_vs_shipped=shipdiff))

out = pd.DataFrame(rows)
# Holm step-down adjustment over all Wilcoxon tests in this table
order = out.p_wilcoxon.sort_values().index
m, running = len(out), 0.0
holm = pd.Series(index=out.index, dtype=float)
for i, idx in enumerate(order):
    running = max(running, min(1.0, (m - i) * out.loc[idx, "p_wilcoxon"]))
    holm[idx] = running
out["p_holm"] = holm
out.to_csv("results/extended_summary.csv", index=False, float_format="%.4g")
print(out.to_string(float_format=lambda x: f"{x:.4g}"))
