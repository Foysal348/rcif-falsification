# RCIF (arXiv 2611.02086): Reproduction and Falsification Report

**Paper.** W. Zhang, S. Amin, G. Perakis, *Reduced Cost Influence Functions for Predict-then-Optimize under Noisy Data*, NeurIPS 2026 (Main Conference, poster). arXiv: 2611.02086v1. OpenReview: `CiBySOXzK9`.
**Code under test.** github.com/william-zhang64/Reduced-Cost-Influence-Functions @ `3b80d92`, unmodified.
**Date.** 2026-12-09.

## Verdict

**My preregistered test supports the claim. A post-hoc finding shows that the advantage depends on a deviation of the code from the protocol the paper states. Under that stated protocol, the claim-card criterion (b) is met.**

1. **Preregistered primary test: supported.**
   - gurobipy 13.0.4 reproduces the authors' shipped results to within 5e-12. This holds for the three methods compared (RCIF, SPO Influence Weight, Unweighted) on all 50 shipped seeds.
   - On the preregistered population (seeds 0–199, code as shipped), RCIF beats SPO Influence Weight: d = +0.0114, Wilcoxon p = 0.0001.
   - Under my preregistration's rules this is SUPPORTED, so the formal falsification strength is **NONE**.
2. **The code deviates from the stated protocol (post-hoc finding).**
   - The paper (p. 8) says that every method except the validation-only ones assigns "each validation point the maximum weight given to any training point, so every method using training data sees the same total data".
   - The code does this for RCIF only. SPO Influence Weight gets weight 1.0.
3. **Under the stated protocol, RCIF's advantage over SPO is no longer significant.**
   - With both methods using their own maximum weight (V2), p = 0.84 on seeds 0–99 and p = 0.27 on seeds 0–199.
   - The 95% CI upper bounds (+0.0086 and +0.0092) are below the gap the paper reports (0.9560 − 0.9437 = 0.0123).
   - So under the stated protocol the claim-card criterion (b), "not significant vs SPO Influence Weight", is met.
4. **The paper's argmin direction rule makes RCIF worse on shortest path.**
   - V3 applies argmin over the code's candidate set. With it, RCIF loses to SPO: p < 0.001 on every seed range.

**How to weigh this.** I decided only after the preregistered runs that the paper's stated protocol is the setting the claim refers to. Weigh items 2–4 as a strong but post-hoc finding: a protocol mismatch that the shipped results depend on. They are not a preregistered falsification.

## 1. Claim and criterion

**Table 1, Shortest Path.** The Table 1 caption (p. 9) reports "Mean test regret over 100 seeds". Iterative Exp. Directed (RCIF) has mean regret 0.9437, lower than SPO Influence Weight (0.9560). The text (p. 9, §7.2) adds "paired p < 0.048 for all methods".

**Claim card.** The claim is falsified if, over 100 seeds in the same setting, any of the following holds:
- (a) RCIF beats Unweighted by less than about 0.03;
- (b) the paired test vs SPO Influence Weight is not significant;
- (c) SPO Influence Weight has the lower mean.

**Preregistration** (`docs/PREREGISTRATION.md`).
- Primary population: seeds 0–199, code as shipped. Seeds 0–99 are reported but are not the decision population.
- The equal-weighting and argmin runs were declared secondary. They "cannot by itself produce a FALSIFIED verdict".

## 2. Setup

| Item | Value |
|---|---|
| Config | `PAPER_CONFIGS["table1_shortest_path"]`, methods from `default_methods(cfg, additional=True)`. The authors ship this data as `table2_sp_corruption__corruption_rate_0.2_raw.csv`. |
| Seeds | 0–99 (the 100 seeds the caption claims) and 100–199 (fresh); one process per seed |
| E13 | Python 3.12, gurobipy 13.0.4, numpy 1.26.4 (the primary environment, because it reproduces the shipped results) |
| E14 | Python 3.14, gurobipy 14.0.0, numpy 2.x |
| pyepo | E13 uses pyepo 1.1.1 `genData` and `shortestPathModel` copied verbatim (`scripts/shim_pyepo`). On seed 5, E14 gives identical results with the real package and with the shim. |
| Statistics | Two-sided Wilcoxon signed-rank; paired t with 95% CI; TOST with ±0.015 margin. d = SPO − RCIF, so d > 0 means RCIF is better. |
| Hardware | Intel i5 laptop, 16 GB RAM, no GPU. The authors used an i7 laptop with 16 GB and no GPU (App. B.7.1). I observed no hardware effect: the authors' numbers reproduced to 5e-12. |

**Runs.**
- `AS_SHIPPED`: the authors' functions, unchanged.
- `V1`: both methods use validation weight 1.0.
- `V2`: both methods use the maximum of their own current training weights. This is the p. 8 protocol.
- `V3`: V2 weighting, plus RCIF with an argmin entering direction (see D2).

The variants are line-for-line copies of the authors' functions. Only the validation-weight value changes, plus the direction rule in V3 (`scripts/variants.py`). V2's RCIF is identical to the shipped RCIF, and V1's SPO is identical to the shipped SPO: both differ by exactly 0.

## 3. Results (E13, matches the authors' shipped results)

### 3.1 Exact reproduction (`results/shipped_match.csv`)

| Method | E13 (gurobipy 13.0.4): max \|Δ\| vs shipped, 50 seeds | E14 (gurobipy 14.0.0) |
|---|---|---|
| Iterative Exp. Directed | 3.4e-12 | 0.068 |
| SPO Influence Weight | 4.3e-12 | 4.3e-12 |
| Unweighted | 4.6e-12 | 4.6e-12 |

The other nine methods in Table 1 were not compared.

RCIF's numbers depend on the solver version. The paper states that its algorithm "takes whichever optimal basis the solver returns" (App. B.6, p. 29) and gives no Gurobi version. The dependence on the solver version is my own inference from these runs.

### 3.2 RCIF vs SPO Influence Weight

| Run | Seeds | RCIF | SPO | d = SPO − RCIF [95% CI] | Wilcoxon p | TOST p |
|---|---|---|---|---|---|---|
| **AS_SHIPPED (preregistered primary)** | **0–199** | 0.9341 | 0.9455 | +0.0114 [+0.0061, +0.0167] | **0.0001** | 0.091 |
| AS_SHIPPED | 0–99 | 0.9424 | 0.9503 | +0.0079 [+0.0011, +0.0148] | 0.042 | 0.022 |
| AS_SHIPPED | 100–199 | 0.9258 | 0.9407 | +0.0149 [+0.0068, +0.0230] | 0.0007 | 0.49 |
| V1 (both 1.0) | 0–99 | 0.9526 | 0.9503 | −0.0022 [−0.0082, +0.0037] | 0.40 | <0.001 |
| V1 (both 1.0) | 0–199 | 0.9455 | 0.9455 | +0.0000 [−0.0048, +0.0049] | 1.00 | <0.001 |
| **V2 (p. 8 protocol)** | **0–99** | 0.9424 | 0.9445 | +0.0021 [−0.0045, +0.0086] | **0.84** | <0.001 |
| V2 (p. 8 protocol) | 100–199 | 0.9258 | 0.9320 | +0.0062 [−0.0015, +0.0139] | 0.19 | 0.013 |
| V2 (p. 8 protocol) | 0–199 | 0.9341 | 0.9382 | +0.0041 [−0.0009, +0.0092] | 0.27 | <0.001 |
| V3 (argmin) | 0–99 | 0.9577 | 0.9445 | −0.0132 [−0.0201, −0.0063] | 0.0007 | 0.30 |
| V3 (argmin) | 0–199 | 0.9535 | 0.9382 | −0.0153 [−0.0201, −0.0105] | <1e-8 | 0.55 |

All E14 results point the same way (`results/summary.csv`).

**A caution on TOST.** The ±0.015 margin is larger than the gap the paper claims (0.0123). The as-shipped 0–99 result also passes it (p = 0.022). TOST therefore cannot separate "no effect" from an effect the size of the paper's own. The informative statistic is the V2 confidence interval: its upper bound, +0.0092 on 200 seeds, excludes the paper's 0.0123.

### 3.3 Claim-card verdict, seeds 0–99

| Criterion | As shipped | Paper's stated protocol (V2) |
|---|---|---|
| (a) RCIF − Unweighted < 0.03 | No (0.058) | No (0.058). Unweighted gives every point weight 1, so its maximum is already 1 and the p. 8 rule leaves it unchanged. V2 RCIF is identical to shipped RCIF. |
| (b) Not significant vs SPO | No (p = 0.042) | **Yes (p = 0.84)** |
| (c) SPO lower mean | No | No |

## 4. Root cause and other discrepancies

| ID | Paper | Code | Effect |
|---|---|---|---|
| D1 | p. 8: validation points get "the maximum weight given to any training point" for every method except the validation-only ones. p. 31 (App. B.7.4): SPO "matches RCIF in data usage". | `methods.py:53` gives RCIF `w.max()`; `methods.py:75` gives SPO `np.ones` (1.0). | On Table 1 SP over 200 seeds, removing the asymmetry shrinks the advantage from +0.0114 to +0.0041. That is about two-thirds of the advantage, and the remainder is not significant. |
| D2 | p. 5: k* = argmin of the normalized margin over violating directions | `lp.py:38-42` returns `ks[-1]`, the last index | Applying argmin over the code's candidate set, which excludes zero-margin degenerate directions, makes RCIF significantly worse on shortest path. The published numbers come from the `ks[-1]` code, so D2 is a description-vs-implementation mismatch and does not by itself undermine those numbers. |
| D3 | Table 1 caption: "over 100 seeds" | `configs.py:63/74`: `n_seeds=50`; shipped CSV holds seeds 0–49 | The Table 1 values equal the 50-seed means exactly. App. B.1 (p. 25) and Table 3 (β = 0.2) correctly say 50 seeds, so this is a caption inconsistency that the paper discloses elsewhere. |
| D4 | p. 9: "paired p < 0.048 for all methods" | Shipped data gives Wilcoxon p = 0.04831 vs SPO | The paper's statement is false by rounding. All other comparisons give p ≤ 0.0011. Minor. |

## 5. Evidence for RCIF

- The shipped numbers are exact and honest.
- RCIF's large gain over Unweighted ERM (+0.058 to +0.068) is real.
- The authors disclose degeneracy (App. B.6) and the cases where robust regression baselines do better (App. B.5.1).
- At corruption rate 0.1, RCIF keeps part of its advantage under the stated protocol (weak evidence; Section 6).

## 6. Robustness checks (Kaggle, gurobipy 13.0.4, numpy 2.x)

I ran three extra tests on Kaggle CPU kernels, each a fresh process per seed:
- the Random LP column of Table 1;
- the Table 2 shortest-path corruption rates 0.1, 0.3 and 0.5;
- three other readings of "maximum weight" on Table 1 SP:
  - V4: SPO uses the exact validation-weight schedule that RCIF uses at each refit;
  - V5 and V6: both methods use a fixed weight of 2.0 or 3.0.

Files: raw data in `results/extended_raw.csv`, statistics in `results/extended_summary.csv`, script `scripts/analyze_extended.py`. Seeds 0–199 for AS_SHIPPED, V2 and V4–V6; seeds 0–99 for V1 and V3.

**Fidelity.**
- Every AS_SHIPPED run matches the authors' shipped CSVs to ≤ 5e-12 on the overlapping seeds: Random LP seeds 0–99, corruption rates seeds 0–49.
- V4's RCIF equals my E13 RCIF exactly, so numpy 2.x on Kaggle changed nothing.

**RCIF vs SPO Influence Weight, seeds 0–199.** d = SPO − RCIF, so d > 0 means RCIF is better (same convention as Section 3.2). p is the two-sided Wilcoxon test; Holm is adjusted over all 41 tests in `extended_summary.csv`.

| Setting | As shipped: d [95% CI], p (Holm) | V2, stated protocol: d [95% CI], p (Holm) |
|---|---|---|
| Random LP | +0.0046 [−0.0014, +0.0105], 0.11 (1.0) | −0.0063 [−0.0118, −0.0008], 0.025 (0.72) |
| SP corruption 0.1 | +0.0086 [+0.0041, +0.0132], 0.0002 (0.009) | +0.0057 [+0.0010, +0.0104], 0.021 (0.63) |
| SP corruption 0.3 | +0.0102 [+0.0044, +0.0160], 0.001 (0.038) | −0.0013 [−0.0067, +0.0041], 0.66 (1.0) |
| SP corruption 0.5 | +0.0085 [+0.0016, +0.0154], 0.034 (0.87) | −0.0028 [−0.0094, +0.0037], 0.26 (1.0) |

| Other readings on Table 1 SP, seeds 0–199 | d [95% CI], p (Holm) |
|---|---|
| V4: SPO follows RCIF's weight schedule | −0.0015 [−0.0067, +0.0037], 0.43 (1.0) |
| V5: both weight 2.0 | −0.0003 [−0.0055, +0.0049], 0.74 (1.0) |
| V6: both weight 3.0 | −0.0038 [−0.0089, +0.0014], 0.039 (0.97) |

**What this shows.**
- **D1 holds in every setting.** Under the code as shipped, RCIF's mean is better than SPO's in all four settings. Under the stated protocol, its advantage shrinks or reverses in every one of them. On Table 1 SP, every reading of "maximum weight" removes the advantage.
- **Random LP, code as shipped.** RCIF vs SPO is not significant over 200 seeds (p = 0.11). Under V2, SPO has the lower mean, but this does not survive the Holm adjustment.
- **Corruption rate 0.1 is the one setting where RCIF keeps part of its advantage under V2.**
  - Over 200 seeds, about two-thirds of the as-shipped gap remains (p = 0.021).
  - The result comes from seeds 0–99 (p = 0.025). On seeds 100–199 it is not significant (p = 0.30), and it does not survive the Holm adjustment (0.63).
  - I report it as weak evidence for a small residual RCIF advantage, not as noise.
- **The argmin variant (V3)** makes RCIF significantly worse than SPO at corruption rates 0.1, 0.3 and 0.5 (p ≤ 0.007), and on Table 1 SP (Section 3.2). On Random LP it has no significant effect (p = 0.31).
- **After the Holm adjustment**, none of the V2, V4, V5 or V6 differences is significant in any setting.

## 7. Independent verification

**Blind replication.** The `scripts/` were written by a separate AI agent (Claude, started with no prior context) that had no access to my earlier analyses or conclusions. It worked only from the authors' repository and a blind brief, which did not mention the suspected issues, expected values, or the location of D1/D2 in the code. It found D1 independently.

**Adversarial review.** Before submission, a second agent with no prior context checked this report against the paper PDF, the authors' code and the CSVs. It reported the following, all of which are corrected in this version:
- a misplaced quotation;
- an outdated scope statement;
- an overstated TOST argument;
- the verdict framing relative to the preregistration;
- the D3 wording.

Neither verification ran on separate hardware or on the hackathon platform.

## 8. Limitations

- Tested: the Shortest Path and Random LP columns of Table 1, and Table 2 SP corruption rates 0.1, 0.3 and 0.5. The NN upstream column was not tested.
- "The maximum weight given to any training point" can be read in several ways. V2 uses each method's own maximum at each refit; V4–V6 test other readings (Section 6).
- V3's argmin keeps the code's candidate set, which excludes zero-margin directions. A literal argmin over all violating directions was not tested.
- About 70 tests were run across variants, settings, seed ranges and solvers. Single results near p = 0.05 should be read with that in mind (Section 6 gives Holm-adjusted values).
- Earlier internal analyses used a non-faithful LP construction and reached wrong conclusions. See `docs/CORRECTIONS.md`.
- Authors contacted on 2026-12-09 (`docs/AUTHOR_NOTE.md`). No response yet.
- Hackathon eligibility for this paper is unconfirmed.
