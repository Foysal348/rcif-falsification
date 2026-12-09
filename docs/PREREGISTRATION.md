> Written 2026-12-09, before the version-matched runs. Kept verbatim as a record. Paths and some details refer to the earlier internal setup that was later corrected (see CORRECTIONS.md); the decision rules below are what REPORT.md is checked against.

# RCIF (arXiv 2611.02086) — v011 Preregistration

Written 2026-12-09, BEFORE running any seed 0..99 / 100..199 under the version-matched solver, and before Phase E.

## Already known (not part of the confirmatory test)
- Shipped `table2_sp_corruption__corruption_rate_0.2_raw.csv` contains 50 seeds (0..49); paper claims 100. (D3, documentary.)
- Gurobi 14.0.0 reproduces 9/12 methods to ~1e-8 but RCIF-family methods (Directed, Exp. Two-Sided, Iterative Exp. Directed, RC Weight) differ by up to 0.073. Gurobi `Threads` setting has no effect (identical output).
- Gurobi 14 exploratory: seeds 0..99 p=0.36 (vs SPO), seeds 100..199 p=0.0035, 0..199 p=0.005.
- pip licenses for gurobipy 11.x and 12.x are expired; only 13.0.x and 14.0.0 can be tested.

## Step C1 — solver identification
For each testable gurobipy version, run SP seeds 0..49 with unmodified code. A version "matches" if max|regret − shipped| ≤ 1e-6 for ALL 12 methods. If none matches, the shipped numbers are declared not reproducible with any available solver, and the confirmatory test uses BOTH 13.0.4 and 14.0.0 (verdict must agree in both, otherwise INCONCLUSIVE).

## Step C2 — confirmatory test (primary)
- Population: Table 1 Shortest Path, corruption 0.2, seeds 0..199 (200 seeds; superset of the paper's claimed 100).
- Primary endpoint: paired difference regret(SPO Influence Weight) − regret(Iterative Exp. Directed).
- Test: two-sided Wilcoxon signed-rank, α = 0.05. Secondary: paired t 95% CI.
- Claim-card (b) "RCIF significantly better than SPO Influence Weight":
  - SUPPORTED if p < 0.05 and mean difference > 0.
  - FALSIFIED if mean difference ≤ 0 with p < 0.05 (SPO significantly better), OR TOST with margin ±0.015 establishes equivalence (p < 0.05).
  - Otherwise INCONCLUSIVE (non-significance is NOT falsification).
- Claim (a) "RCIF beats Unweighted by ≥ ~0.03": FALSIFIED if upper 95% CI of the gain < 0.03.
- The seeds 0..99 subset is reported but is NOT the decision population (we know it is a favorable subset).

## Phase E — corrected experiment (secondary, explanatory)
Same seeds 0..199, applying identical validation weight (w.max()) to all weighted methods and corrected argmin direction. Reported as a sensitivity analysis; it cannot by itself produce a FALSIFIED verdict on the paper's claim.

## Strength language
- STRONG falsification: preregistered C2 rule says FALSIFIED in every testable solver.
- WEAK: falsified only in a subset/solver/seed range.
- NONE: SUPPORTED or INCONCLUSIVE.
