"""Merge Kaggle extended outputs, check AS_SHIPPED against shipped CSVs, and compute RCIF vs SPO statistics."""
import glob, sys, numpy as np, pandas as pd
from scipy import stats
SHIP = {"rlp": "table1_random_lp_raw.csv", "sp_c0.1": "table2_sp_corruption__corruption_rate_0.1_raw.csv",
        "sp_c0.3": "table2_sp_corruption__corruption_rate_0.3_raw.csv", "sp_c0.5": "table2_sp_corruption__corruption_rate_0.5_raw.csv",
        "sp": "table1_shortest_path_raw.csv"}
R, S, U = "Iterative Exp. Directed", "SPO Influence Weight", "Unweighted"
shipdir = sys.argv[1]
df = pd.concat([pd.read_csv(f) for f in glob.glob("results/_kaggle_ext/*/extended_*.csv")])
df = df.sort_values(["setting", "run", "seed", "method"])
df.to_csv("results/extended_raw.csv", index=False, float_format="%.12g")
rows = []
for (st, run), g in df.groupby(["setting", "run"]):
    p = g.pivot(index="seed", columns="method", values="regret")
    d = p[R] - p[S]
    t = stats.ttest_rel(p[R], p[S]); ci = t.confidence_interval()
    tost = max(stats.ttest_1samp(d, -0.015, alternative="greater").pvalue, stats.ttest_1samp(d, 0.015, alternative="less").pvalue)
    shipdiff = np.nan
    if run == "AS_SHIPPED" or (run == "V4" and st == "sp"):
        if run == "V4":
            e = pd.read_csv("results/raw_regret.csv"); e = e[(e.env == "E13") & (e.run == "AS_SHIPPED")]
            sh = e.pivot(index="seed", columns="method", values="regret")
        else:
            sh = pd.read_csv(f"{shipdir}/{SHIP[st]}").rename(columns=str.lower).pivot(index="seed", columns="method", values="regret")
        common = p.index.intersection(sh.index); cols = [R] if run == "V4" else [R, S, U]
        shipdiff = float(np.abs(p.loc[common, cols].values - sh.loc[common, cols].values).max())
    rows.append(dict(setting=st, run=run, n=len(p), rcif=p[R].mean(), spo=p[S].mean(),
                     unw=p[U].mean() if U in p else np.nan, diff=d.mean(), ci_lo=ci.low, ci_hi=ci.high,
                     p_wilcoxon=stats.wilcoxon(p[R], p[S]).pvalue, p_tost=tost, max_abs_vs_shipped=shipdiff))
out = pd.DataFrame(rows); out.to_csv("results/extended_summary.csv", index=False, float_format="%.4g")
print(out.to_string(float_format=lambda x: f"{x:.4g}"))
