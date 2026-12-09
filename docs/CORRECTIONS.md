# Corrections to earlier internal analyses

Two earlier internal versions of this study, v010 (2026-12-06) and v011 (2026-12-09, before blind verification), replaced pyepo's `shortestPathModel` with a hand-written "pure" LP (`make_shortest_path_lp_pure`). That LP builds the same polytope but orders the constraints differently. The shortest-path LPs are degenerate, so Gurobi returned different optimal bases, and that changed the reduced-cost directions RCIF uses.

The error went unnoticed because Unweighted and SPO Influence Weight do not depend on the basis. Those two methods matched the shipped results to 1e-8, and we wrongly took that as validation of the whole pipeline. The three RCIF-family methods (Directed, Exp. Two-Sided, Iterative Exp. Directed) were off by up to 0.076 per seed.

**Claims withdrawn:**

| Earlier claim | Status |
|---|---|
| "No Gurobi version reproduces the shipped RCIF numbers" | Wrong. gurobipy 13.0.4 with pyepo's model reproduces them to 5e-12. |
| "Seeds 0–99: RCIF vs SPO p = 0.36 / 0.39 (criterion b met as shipped)" | Wrong. The faithful as-shipped result is p = 0.042. |
| "With equal validation weighting, SPO is significantly better" | Wrong. With equal weighting the two methods are equivalent. |
| "RCIF's significance flips with solver version (p = 0.023 vs 0.24)" | Artifact of the wrong LP. |

**Claims that survive, now confirmed with the faithful setup:** D1 (asymmetric validation weighting) explains the advantage; D2 (the argmin rule makes RCIF worse); D3 (50 seeds, not 100).

**Lesson.** Validate a reproduction on the output of the method under test, not on baselines that are insensitive to the change.
