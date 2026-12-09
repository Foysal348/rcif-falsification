# RCIF (arXiv 2611.02086): Reproduction and Falsification Report

**Paper.** W. Zhang, S. Amin, G. Perakis, *Reduced Cost Influence Functions for Predict-then-Optimize under Noisy Data*, NeurIPS 2026 (Main Conference, poster). arXiv: 2611.02086v1. OpenReview: `CiBySOXzK9`.
**Code under test.** github.com/william-zhang64/Reduced-Cost-Influence-Functions @ `3b80d92`, unmodified.
**Date.** 2026-12-09.

## Verdict

**The headline claim holds as the code is shipped, and fails under the protocol the paper states.**

1. **As shipped, it reproduces exactly.**
   - gurobipy 13.0.4 reproduces the authors' raw results to within 5e-12, on all 50 shipped seeds.
   - On the paper's 100 seeds, RCIF beats SPO Influence Weight: Wilcoxon p = 0.042.
2. **The code deviates from the stated protocol.**
   - The paper (p. 8) says every training-data method gives validation points "the maximum weight given to any training point". The code does this for RCIF only. SPO Influence Weight gets weight 1.0.
3. **Under the stated protocol, the claim-card criterion (b) is met.**
   - The criterion is "paired test vs SPO Influence Weight not significant over 100 seeds". With both methods using max weight, p = 0.84, and TOST establishes equivalence within ±0.015.
   - The same holds over 200 seeds (p = 0.27).
4. **The paper's own algorithm makes RCIF worse.**
   - With the entering-direction rule as written in the paper (argmin, p. 5), RCIF loses to SPO: p < 0.001 on every seed range.

**Disclosure.** My preregistration (`docs/PREREGISTRATION.md`) named the as-shipped code on seeds 0–199 as the primary test. That test supports the claim. It treated the equal-weighting run as a secondary sensitivity analysis that "cannot by itself produce a FALSIFIED verdict". I concluded only afterwards that the paper's stated protocol is the setting the claim refers to, so that the protocol mismatch decides the verdict. I report both results in full and leave the weighting of the two to the reader.

## 1. Claim and criterion

**Table 1, Shortest Path.** Iterative Exp. Directed (RCIF) has mean regret 0.9437 "over 100 seeds", lower than SPO Influence Weight (0.9560), with "paired p < 0.048 against every method".

**Claim card.** The claim is falsified if, over 100 seeds in the same setting, any of the following holds:
- (a) RCIF beats Unweighted by less than about 0.03;
- (b) the paired test vs SPO Influence Weight is not significant;
- (c) SPO Influence Weight has the lower mean.

## 2. Setup

| Item | Value |
|---|---|
| Config | `PAPER_CONFIGS["table1_shortest_path"]`, methods from `default_methods(cfg, additional=True)` |
| Seeds | 0–99 (the paper's claimed 100) and 100–199 (fresh); one process per seed |
| E13 | Python 3.12, gurobipy 13.0.4, numpy 1.26.4 (the primary environment, because it reproduces the shipped results) |
| E14 | Python 3.14, gurobipy 14.0.0, numpy 2.x |
| pyepo | E13 uses pyepo 1.1.1 `genData` and `shortestPathModel` copied verbatim (`scripts/shim_pyepo`). On seed 5, E14 gives identical results with the real package and with the shim. |
| Statistics | Two-sided Wilcoxon signed-rank; paired t with 95% CI; TOST with ±0.015 margin. d = SPO − RCIF, so d > 0 means RCIF is better. |
| Hardware | Intel i5 laptop, 16 GB RAM, no GPU. The authors used an i7 laptop with 16 GB (App. B.7). Gurobi results do not depend on the CPU. |

**Runs.**
- `AS_SHIPPED`: the authors' functions, unchanged.
- `V1`: both methods use validation weight 1.0.
- `V2`: both methods use the maximum of their own current training weights. This is the p. 8 protocol.
- `V3`: V2 weighting, plus RCIF with the paper's argmin entering direction.

The variants re-implement only the validation-weight line (`scripts/variants.py`). V2's RCIF is identical to the shipped RCIF, and V1's SPO is identical to the shipped SPO.

## 3. Results (E13, matches the authors' shipped results)

### 3.1 Exact reproduction (`results/shipped_match.csv`)

| Method | E13 (gurobipy 13.0.4): max \|Δ\| vs shipped, 50 seeds | E14 (gurobipy 14.0.0) |
|---|---|---|
| Iterative Exp. Directed | 3.4e-12 | 0.068 |
| SPO Influence Weight | 4.3e-12 | 4.3e-12 |
| Unweighted | 4.6e-12 | 4.6e-12 |

RCIF's numbers depend on the solver version. The paper itself notes, in Appendix B.6, that the basis chosen on degenerate LPs matters. The paper does not state its Gurobi version.

### 3.2 RCIF vs SPO Influence Weight

| Run | Seeds | RCIF | SPO | d = SPO − RCIF [95% CI] | Wilcoxon p | TOST p |
|---|---|---|---|---|---|---|
| AS_SHIPPED | 0–99 | 0.9424 | 0.9503 | +0.0079 [+0.0011, +0.0148] | **0.042** | 0.022 |
| AS_SHIPPED | 100–199 | 0.9258 | 0.9407 | +0.0149 [+0.0068, +0.0230] | 0.0007 | 0.49 |
| AS_SHIPPED | 0–199 | 0.9341 | 0.9455 | +0.0114 [+0.0061, +0.0167] | 0.0001 | 0.091 |
| V1 (both 1.0) | 0–99 | 0.9526 | 0.9503 | −0.0022 [−0.0082, +0.0037] | 0.40 | <0.001 |
| V1 (both 1.0) | 0–199 | 0.9455 | 0.9455 | +0.0000 [−0.0048, +0.0049] | 1.00 | <0.001 |
| **V2 (p. 8 protocol)** | **0–99** | 0.9424 | 0.9445 | +0.0021 [−0.0045, +0.0086] | **0.84** | <0.001 |
| V2 (p. 8 protocol) | 100–199 | 0.9258 | 0.9320 | +0.0062 [−0.0015, +0.0139] | 0.19 | 0.013 |
| V2 (p. 8 protocol) | 0–199 | 0.9341 | 0.9382 | +0.0041 [−0.0009, +0.0092] | 0.27 | <0.001 |
| V3 (paper's argmin) | 0–99 | 0.9577 | 0.9445 | −0.0132 [−0.0201, −0.0063] | 0.0007 | 0.30 |
| V3 (paper's argmin) | 0–199 | 0.9535 | 0.9382 | −0.0153 [−0.0201, −0.0105] | <1e-8 | 0.55 |

All E14 results point the same way (`results/summary.csv`).

### 3.3 Claim-card verdict, seeds 0–99

| Criterion | As shipped | Paper's stated protocol (V2) |
|---|---|---|
| (a) RCIF − Unweighted < 0.03 | No (0.058) | No (0.058). Unweighted gives every point weight 1, so its maximum is already 1 and the p. 8 rule leaves it unchanged; V2 RCIF is identical to shipped RCIF. |
| (b) Not significant vs SPO | No (p = 0.042) | **Yes (p = 0.84; equivalent)** |
| (c) SPO lower mean | No | No |

## 4. Root cause

| ID | Paper | Code | Effect |
|---|---|---|---|
| D1 | p. 8: validation points get "the maximum weight given to any training point" for all training-data methods. p. 31: SPO "matches RCIF in data usage". | `methods.py:53` gives RCIF `w.max()`; `methods.py:75` gives SPO `1.0` | Accounts for the whole RCIF-vs-SPO advantage (Section 3.2) |
| D2 | p. 5: k* = argmin of the normalized margin over violating directions | `lp.py:38-42` returns `ks[-1]` (last index) | The paper's rule makes RCIF significantly worse |
| D3 | Table 1 caption: "100 seeds" | `configs.py:63/74`: `n_seeds=50`; shipped CSV holds seeds 0–49 | The 100-seed claim was never run |
| D4 | "paired p < 0.048" | Shipped data gives p = 0.0483 | Precision |

## 5. Evidence for RCIF

- The shipped numbers are exact and honest.
- RCIF's large gain over Unweighted ERM (+0.058 to +0.068) is real.
- The authors disclose degeneracy (App. B.6) and the cases where robust regression baselines do better (App. B.5.1).

## 6. Independent verification

The `scripts/` were written by a separate AI agent (Claude, started with no prior context) that had no access to my earlier analyses or conclusions. It worked only from the authors' repository and a blind brief, which did not mention the suspected issues, expected values, or the location of D1/D2 in the code. It found D1 independently.

The verification did not run on separate hardware or on the hackathon platform.

## 7. Limitations

- Only Shortest Path (Table 1) was tested. Random LP and NN upstream were not.
- V2 reads "maximum weight given to any training point" as each method's own maximum, recomputed at each refit. Another reading is possible.
- Earlier internal analyses used a non-faithful LP construction and reached wrong conclusions. See `docs/CORRECTIONS.md`.
- Authors contacted on 2026-12-09 (`docs/AUTHOR_NOTE.md`). No response yet.
- Hackathon eligibility for this paper is unconfirmed.

## Robustness checks (Kaggle, gurobipy 13.0.4, numpy 2.x)

I ran three extra tests: the Random LP column of Table 1, the Table 2 shortest-path corruption rates (0.1, 0.3, 0.5), and three alternative readings of "maximum weight" (V4: SPO validation weight copies RCIF's per-refit schedule; V5/V6: both methods use a fixed weight of 2.0/3.0). Raw data: `results/extended_raw.csv`; summary: `results/extended_summary.csv`; script: `scripts/analyze_extended.py`.

**Fidelity.** Every AS_SHIPPED run matches the authors' shipped CSVs to ≤5e-12 on the overlapping seeds, and V4's RCIF matches my E13 run exactly, so numpy 2.x did not change results.

RCIF − SPO mean regret (negative = RCIF better), Wilcoxon p:

| Setting | As shipped | V2 (each method's own max weight) |
|---|---|---|
| Random LP (100 seeds) | −0.0058, p=0.090 | +0.0066, p=0.15 |
| SP corruption 0.1 | −0.0127, p=0.0004 | **−0.0086, p=0.025** |
| SP corruption 0.3 | −0.0083, p=0.076 | +0.0025, p=0.46 |
| SP corruption 0.5 | −0.0106, p=0.050 | −0.0014, p=0.83 |

| Alternative reading on Table 1 SP (200 seeds) | RCIF − SPO, p |
|---|---|
| V4 SPO follows RCIF's weight schedule | +0.0015, p=0.43 |
| V5 both weight 2.0 | +0.0003, p=0.74 |
| V6 both weight 3.0 | +0.0038, p=0.039 (SPO better) |

**Reading.** In every setting, equalising the validation weight shrinks or reverses RCIF's advantage, which supports D1 as a general mechanism. Under every alternative reading of "maximum weight" the Table 1 advantage disappears. One honest exception: at corruption rate 0.1, RCIF still beats SPO under V2 (p=0.025, about two-thirds of the as-shipped gap), so there RCIF's advantage is not fully explained by the weighting asymmetry. The argmin variant (V3) makes RCIF worse in all four settings.
