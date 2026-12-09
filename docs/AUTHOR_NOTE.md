> Sent by email on 2026-12-09 (to all three authors). The body below was sent as plain text without code formatting; wording and numbers are identical.

To: wzhang64@mit.edu
Cc: amins@mit.edu, georgiap@mit.edu
Subject: Reproduction of RCIF (arXiv 2611.02086): validation weighting in Table 1, Shortest Path

Dear Dr. Zhang, Prof. Amin and Prof. Perakis,

Congratulations on the NeurIPS 2026 acceptance. I am reproducing "Reduced Cost Influence Functions for Predict-then-Optimize under Noisy Data" for a reproduction study. Your public repository (commit 3b80d92) made this easy. Thank you for releasing it.

The full study (code, per-seed results and report) is at https://github.com/Foysal348/rcif-falsification. I'm writing to you directly so you can correct anything I've misunderstood, and I will update the report with your answer.

1. Exact reproduction. Setup: gurobipy 13.0.4 and your repository code, unmodified. pyepo could not be installed in that environment, so I used the pyepo 1.1.1 `genData` and `shortestPathModel` code verbatim.

   With that setup I reproduce the shipped `table2_sp_corruption__corruption_rate_0.2_raw.csv` for all 50 shipped seeds. Iterative Exp. Directed, SPO Influence Weight and Unweighted all match to within 5e-12.

   gurobipy 14.0.0 does not reproduce the Iterative Exp. Directed rows (differences up to 0.068), although the other two methods match. Could you confirm which Gurobi version you used?

2. Validation weighting. Section 7 (p. 8) says the clean validation set is folded in for all training-data methods, "assigning each validation point the maximum weight given to any training point". Appendix B.7.4 (p. 31) says SPO Influence Weight "matches RCIF in data usage".
   In the code, `fit_rcif_exp_iterative` gives validation points `w.max()` (`rcif/methods.py:53`). `fit_spo_influence` gives them 1.0 (`rcif/methods.py:75`).
   Shortest Path, seeds 0–99, gurobipy 13.0.4 (two-sided Wilcoxon, RCIF vs SPO Influence Weight):
   - As shipped: mean regret 0.9424 vs 0.9503, p = 0.042.
   - Both methods use their own maximum training weight for validation, as I read p. 8: 0.9424 vs 0.9445, p = 0.84. Here SPO uses the max of its current weights at each refit, as RCIF does.
   - Both methods use weight 1.0: 0.9526 vs 0.9503, p = 0.40.
   Is the asymmetry intended? If so, I'd like to describe the reason correctly.

3. Seed count. The Table 1 caption says 100 seeds. The Shortest Path column is built from the 50-seed `table2_sp_corruption` run (`rcif/configs.py:74`, `n_seeds=50`; `scripts/make_tables.py:28`), and the shipped raw CSV contains seeds 0–49.

4. Entering direction. For incorrect validation points, Section 5.1.2 (p. 5) defines k* as the argmin of the normalized margin s_k(ĉ_v, B_v)/‖δ(B_v, k)‖ over the true-cost-violating directions. `LPSolution.entering_direction` (`rcif/lp.py:38-42`) builds that same candidate set but returns `ks[-1]`, which is the last index rather than the argmin. When I implement the argmin, RCIF's Shortest Path regret increases. Seeds 0–99, gurobipy 13.0.4, both methods using their own maximum weight for validation: 0.9577 vs SPO 0.9445, p < 0.001. Am I reading the argmin correctly?

Everything can be rerun with `scripts/run_all.sh`; per-seed results are in `results/raw_regret.csv`. I'm happy to rerun under settings you suggest. I'll include any response you send, or any correction, in the write-up.

Best regards,
Md Foysal Emon Shanto
BSc in CSE, Jashore University of Science and Technology, Jashore, Bangladesh
