# RCIF Falsification Study (arXiv 2611.02086, NeurIPS 2026)

This is a reproduction and falsification study of the Table 1 (Shortest Path) claim in *Reduced Cost Influence Functions for Predict-then-Optimize under Noisy Data* (Zhang, Amin, Perakis).

## Result in one paragraph

The authors' code reproduces their shipped results exactly with gurobipy 13.0.4: max error 5e-12 on all 50 shipped seeds. As shipped, RCIF beats the SPO Influence Weight baseline (p = 0.042, 100 seeds). The code does not follow the protocol stated in the paper, though. Only RCIF gives the clean validation points the maximum training weight; the baseline gets weight 1.0. When both methods follow the paper's stated rule, the advantage disappears (p = 0.84, equivalent within ±0.015), which meets the claim card's falsification criterion (b). With the entering-direction rule as written in the paper, RCIF does significantly worse. Full details, numbers and caveats are in [REPORT.md](REPORT.md).

## Repository layout

```
README.md            this file
REPORT.md            full report: verdict, results, root cause, limitations
requirements.txt     pinned environment (gurobipy 13.0.4)
docs/
  PREREGISTRATION.md decision rules written before the confirmatory runs
  BLIND_BRIEF.md     the only instructions the independent replicator received
  CORRECTIONS.md     errors in our earlier internal analyses, and what was withdrawn
  AUTHOR_NOTE.md     message sent to the authors before publication
  SOURCES.md         paper passages, OpenReview, code, and other public sources
scripts/
  run_seed.py        one (environment, seed) job: AS_SHIPPED + variants V1-V3
  variants.py        V1/V2 validation weighting, V3 argmin rule (authors' repo untouched)
  run_all.sh         all 200 seeds x 2 environments, 8 in parallel, resumable
  analyze.py         merges per-seed CSVs and computes Wilcoxon, paired-t CI, TOST
  check_shipped.py   compares AS_SHIPPED results with the authors' shipped CSV
  shim_pyepo/        verbatim PyEPO 1.1.1 code (MIT), used when torch is unavailable
  shim_torch/        import-only stub; the linear model never calls torch
results/
  raw_regret.csv     every regret: env, run, seed, method, regret (3,600 rows)
  summary.csv        statistics per environment x run x seed range
  shipped_match.csv  max |ours - shipped| per method (exact reproduction check)
```

## Reproduce

```bash
git clone https://github.com/william-zhang64/Reduced-Cost-Influence-Functions external/RCIF
git -C external/RCIF checkout 3b80d92
python -m venv .venv13 && .venv13/Scripts/pip install -r requirements.txt     # Linux/macOS: .venv13/bin/pip

PY13=.venv13/Scripts/python PY14=/path/to/python-with-gurobipy-14.0.0 bash scripts/run_all.sh
python scripts/analyze.py          # -> results/raw_regret.csv, results/summary.csv
python scripts/check_shipped.py    # -> results/shipped_match.csv
```

Runtime is about 2 hours on an 8-thread laptop CPU, and no GPU is needed. To run only the primary environment, drop the `E14` jobs from `run_all.sh`. The free pip licence of gurobipy is enough for this problem size.

## Licence and credit

- Analysis code in this repository: MIT.
- The study runs the authors' RCIF code (MIT, © 2026 william-zhang64) unmodified, from `external/RCIF`.
- `scripts/shim_pyepo` holds PyEPO code (MIT, Bo Tang).
