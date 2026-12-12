---
title: RCIF falsification (arXiv 2611.02086)
emoji: 🔍
colorFrom: indigo
colorTo: gray
sdk: static
pinned: false
license: mit
tags:
  - arxiv:2611.02086
  - neurips-2026
---

# Does RCIF really beat its baseline? A falsification study of arXiv 2611.02086

**Paper:** *Reduced Cost Influence Functions for Predict-then-Optimize under Noisy Data*. W. Zhang, S. Amin, G. Perakis. NeurIPS 2026, main conference poster.
[arXiv](https://arxiv.org/abs/2611.02086) · [OpenReview](https://openreview.net/forum?id=CiBySOXzK9) · [authors' code](https://github.com/william-zhang64/Reduced-Cost-Influence-Functions)

**Status:** complete for Table 1 (Shortest Path, Random LP) and Table 2 corruption rates 0.1–0.5. Authors contacted on 2026-12-09; no response yet.

---

## Why this repository exists

This is an entry to the **NeurIPS 2026 ML Intern Reproductions Hackathon (Best Falsification Award)**. Each entry takes one published claim and tests it as hard as possible, under the authors' own protocol. It then reports whether the claim survives, and why.

**The claim tested.** On the shortest-path benchmark (Table 1), the paper's method RCIF ("Iterative Exp. Directed") reaches lower decision regret than the closest baseline, SPO Influence Weight. That baseline uses the same data and the same influence machinery and differs only in the scoring direction. The paper reports the gap as statistically significant over 100 seeds.

**The pre-agreed falsification test (claim card).** The claim counts as falsified if, over 100 seeds, the paired test of RCIF against SPO Influence Weight is not significant.

## Verdict: falsified (under the paper's stated protocol)

The claim does not hold under the setup the paper describes. The as-shipped code does support it, and that was my preregistered primary test. Both are reported below.

**Kind of problem:** the result doesn't hold under the paper's own setup.
**Agent trace:** [Foysal348/rcif-falsification-trace](https://huggingface.co/datasets/Foysal348/rcif-falsification-trace) (raw Claude Code session; personal data redacted).
**Script that shows it:** [`falsify/show_bug.py`](falsify/show_bug.py). It runs about 2 minutes on a CPU (3 live seeds plus the full 200-seed statistics).

### Paper vs my numbers (Table 1, Shortest Path, mean test regret; lower is better)

| | RCIF (Iterative Exp. Directed) | SPO Influence Weight | Gap | Paired test |
|---|---|---|---|---|
| Paper (Table 1; caption says 100 seeds, values are 50-seed means) | 0.9437 | 0.9560 | 0.0123 | "p < 0.048 for all methods" |
| Mine, as shipped, seeds 0–49 (authors' CSV reproduced to 5e-12) | 0.9437 | 0.9560 | 0.0123 | Wilcoxon p = 0.048 |
| Mine, as shipped, seeds 0–199 (preregistered primary) | 0.9341 | 0.9455 | 0.0114 | p = 0.0001 |
| Mine, paper's stated protocol (V2), seeds 0–99 | 0.9424 | 0.9445 | 0.0021 | p = 0.84 |
| Mine, paper's stated protocol (V2), seeds 0–199 | 0.9341 | 0.9382 | 0.0041 [95% CI −0.0009, +0.0092] | p = 0.27 |

## What I found

| Question | Answer | Evidence |
|---|---|---|
| Can the authors' numbers be reproduced? | **Yes, exactly.** gurobipy 13.0.4 matches their shipped results to within 5e-12 on all 50 shipped seeds, for the three methods compared (RCIF, SPO, Unweighted). | `results/shipped_match.csv` |
| Does RCIF beat SPO when the code is run as shipped? (my preregistered test) | **Yes.** p = 0.0001 on seeds 0–199 (p = 0.042 on seeds 0–99). The claim is supported under my preregistration. | `results/summary.csv` |
| Does the code follow the paper's stated protocol? | **No.** The paper (p. 8) gives the validation points of every method that uses training data the maximum training weight. The code does this for RCIF only, and gives SPO weight 1.0. | `rcif/methods.py:53` vs `:75` |
| Does RCIF beat SPO under the paper's stated protocol? | **No significant advantage.** p = 0.84 on seeds 0–99, p = 0.27 on 0–199. The 95% CI upper bound (+0.009) is below the paper's gap (0.012). | `results/summary.csv` (V2) |
| What if RCIF uses the argmin direction rule described in the paper (p. 5)? | RCIF becomes **significantly worse** than SPO on shortest path (p < 0.001). | `results/summary.csv` (V3) |
| Was the "100 seeds" in the Table 1 caption actually run? | **No.** The values are 50-seed means; App. B.1 of the paper correctly says 50. | `rcif/configs.py`, shipped CSV |

**Bottom line.**
- The numbers in the paper are genuine.
- As shipped, RCIF beats SPO Influence Weight, and my preregistered test supports the claim.
- Most of that advantage (about two-thirds on Table 1 SP) comes from giving only RCIF extra weight on the clean validation set, against the protocol the paper describes. Under that described protocol the advantage is not significant, so the claim card's condition (b) is met. This is a post-hoc finding.
- The pattern holds on Random LP and corruption rates 0.3 and 0.5. At corruption rate 0.1, RCIF keeps part of its advantage; this is weak evidence and does not survive a multiple-comparison adjustment (see REPORT.md, Section 6).
- RCIF's large gain over plain unweighted training is real and is unaffected.

**Please read these caveats before citing the verdict:**
- My preregistered primary test was the as-shipped code; on it the claim holds, so the formal falsification strength under my preregistration is NONE.
- I judged afterwards that the paper's stated protocol is the setting the claim refers to. Both results are reported in full.
- The NN upstream column of Table 1 was not tested.

See [REPORT.md](REPORT.md) for the full analysis.

## How the study was done

1. **Exact reproduction first.** I ran the authors' code unmodified and required a bit-level match with their published raw results before trying anything else.
2. **Controlled variants.** I changed one thing at a time, without editing the authors' repository:
   - **V1:** both methods give validation points weight 1.0.
   - **V2:** both give the maximum of their own training weights. This is the paper's stated rule.
   - **V3:** V2, plus the paper's argmin direction for RCIF.
3. **200 seeds, two solver versions.** Seeds 0–99 (the paper's 100) plus 100–199, on gurobipy 13.0.4 and 14.0.0. Tests: Wilcoxon signed-rank, paired-t 95% CI, and TOST equivalence.
4. **Blind, independent replication.** The final code was written by a separate AI agent (Claude, started with no prior context) that saw only the paper's repository and a neutral brief ([docs/BLIND_BRIEF.md](docs/BLIND_BRIEF.md)). It found the weighting asymmetry on its own.
5. **Errors disclosed.** Earlier internal versions of this study contained a mistake, which the blind replication caught. What was withdrawn is listed in [docs/CORRECTIONS.md](docs/CORRECTIONS.md).

## Repository layout

```
README.md              overview (this file)
REPORT.md              full report: verdict, all numbers, root cause, limitations
requirements.txt       pinned environment (gurobipy 13.0.4)
LICENSE                MIT
docs/
  PREREGISTRATION.md   decision rules fixed before the confirmatory runs
  BLIND_BRIEF.md       the only instructions the independent replicator received
  CORRECTIONS.md       mistakes in earlier internal versions, and what was withdrawn
  AUTHOR_NOTE.md       message sent to the authors
  SOURCES.md           paper passages and public sources used
falsify/
  show_bug.py          the script that shows the problem (entry point, about 2 minutes on a CPU)
logs/
  local/               per-seed logs of the 200-seed x 2-solver study
  kaggle/              logs of the robustness runs on Kaggle CPU kernels
scripts/
  run_seed.py          one (solver version, seed) job: as-shipped run + variants V1-V3
  variants.py          the variants; the authors' repository is never modified
  run_all.sh           all 200 seeds x 2 solver versions, 8 in parallel, resumable
  analyze.py           merges results; Wilcoxon, paired-t CI, TOST
  check_shipped.py     exact-reproduction check against the authors' shipped CSV
  run_extended.py      robustness runs: Random LP, corruption rates, variants V4-V6
  analyze_extended.py  merges Kaggle outputs; statistics, Holm adjustment, shipped check
  shim_pyepo/          verbatim PyEPO 1.1.1 code (MIT), for environments without torch
  shim_torch/          import-only stub; the linear model never calls torch
results/
  raw_regret.csv       every result: env, run, seed, method, regret (3,600 rows)
  summary.csv          statistics per solver version x run x seed range
  shipped_match.csv    max |reproduced - shipped| per method
  extended_raw.csv     robustness results: setting, run, seed, method, regret
  extended_summary.csv robustness statistics per setting x run x seed range
```

## Reproduce

You need Python 3.12 and a CPU; no GPU. The free pip licence of gurobipy is enough.

```bash
git clone https://github.com/Foysal348/rcif-falsification && cd rcif-falsification
git clone https://github.com/william-zhang64/Reduced-Cost-Influence-Functions external/RCIF
git -C external/RCIF checkout 3b80d92

python -m venv .venv13
.venv13/bin/pip install -r requirements.txt        # Windows: .venv13\Scripts\pip

# Quick check (about 2 minutes): shows the problem on 3 live seeds, plus the 200-seed statistics
.venv13/bin/python falsify/show_bug.py

# Full study (about 2 hours on an 8-thread laptop)
PY13=.venv13/bin/python PY14=/path/to/python-with-gurobipy-14.0.0 bash scripts/run_all.sh
python scripts/analyze.py          # writes results/raw_regret.csv and results/summary.csv
python scripts/check_shipped.py    # writes results/shipped_match.csv
```

To run only the primary solver version, remove `E14` from the loop in `scripts/run_all.sh`.

## Licence and credit

- The analysis code in this repository is released under MIT ([LICENSE](LICENSE)).
- The authors' RCIF code (MIT, © 2026 william-zhang64) is run unmodified and is not redistributed here.
- `scripts/shim_pyepo` contains PyEPO code (MIT, Bo Tang); see its NOTICE.

All credit for RCIF belongs to its authors, who released clean, complete code that made an exact reproduction possible. This study is about one comparison in the paper, not about the method as a whole.
