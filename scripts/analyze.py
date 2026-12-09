"""Merge per-seed CSVs (results/raw/) and compute paired statistics.

Usage: python scripts/analyze.py
Writes results/raw_regret.csv (all seeds) and results/summary.csv.
d = SPO - RCIF, so a positive d means RCIF has the lower regret.
Tests: two-sided Wilcoxon signed-rank, paired t (95% CI), TOST with margin +/-0.015.
"""
import glob, os, sys
import numpy as np, pandas as pd
from scipy import stats
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results")
df = pd.concat(pd.read_csv(f) for f in glob.glob(os.path.join(OUT, "raw", "*.csv")))
df = df.sort_values(["env", "run", "seed", "method"])
df.to_csv(os.path.join(OUT, "raw_regret.csv"), index=False, float_format="%.12g")
R, S, U = "Iterative Exp. Directed", "SPO Influence Weight", "Unweighted"
M = 0.015
rows = []
for (env, run), g in df.groupby(["env", "run"]):
    w = g.pivot(index="seed", columns="method", values="regret")
    for lab, lo, hi in [("0-99", 0, 99), ("100-199", 100, 199), ("0-199", 0, 199)]:
        x = w.loc[lo:hi].dropna(subset=[R, S])
        d = (x[S] - x[R]).values; n = len(d)
        mu, se = d.mean(), d.std(ddof=1) / np.sqrt(n)
        tc = stats.t.ppf(0.975, n - 1)
        p_t = stats.ttest_rel(x[S], x[R]).pvalue
        p_w = stats.wilcoxon(d).pvalue
        # TOST: H0 |mu|>=M; equivalence if both one-sided p<0.05
        p_lo = 1 - stats.t.cdf((mu + M) / se, n - 1)
        p_hi = stats.t.cdf((mu - M) / se, n - 1)
        p_tost = max(p_lo, p_hi)
        r = dict(env=env, run=run, seeds=lab, n=n, mean_RCIF=x[R].mean(), mean_SPO=x[S].mean(),
                 mean_Unw=x[U].mean() if U in x else np.nan,
                 Unw_minus_RCIF=(x[U] - x[R]).mean() if U in x else np.nan,
                 d_SPO_minus_RCIF=mu, ci_lo=mu - tc * se, ci_hi=mu + tc * se, p_t=p_t,
                 p_wilcoxon=p_w, p_TOST=p_tost, equivalent=p_tost < 0.05,
                 nan_count=int(w.loc[lo:hi].isna().sum().sum()))
        rows.append(r)
res = pd.DataFrame(rows)
res.to_csv(os.path.join(OUT, "summary.csv"), index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(res.round(4).to_string(index=False))
