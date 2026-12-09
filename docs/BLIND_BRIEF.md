# Independent replication brief: RCIF (arXiv 2611.02086), Shortest Path

You are an independent replicator. Write your own runner and analysis from scratch. Do not read or reuse any other files in the parent project folder: no other `rcif_*`, `v0*`, `work/exp_*` or `kaggle_*` folders, and no reports. Only these sources are allowed:
- the authors' repository (read-only), at `D:\Hugging Face\NeurIPS 2026 Best Falsification Research\work\repos\RCIF`, commit 3b80d92;
- this brief;
- your own outputs.

The repository is checked out at a pinned commit. Do not modify it. Implement any variant by subclassing or wrapping in your own files.

## Claim under test
Paper, Table 1, Shortest Path column: "Iterative Exp. Directed" (RCIF) has lower mean regret than "SPO Influence Weight", paired test significant, over 100 seeds.

Claim-card criterion: the claim is falsified if, over 100 seeds in the same setting, any one holds:
- (a) RCIF beats "Unweighted" by less than ~0.03;
- (b) the paired test RCIF vs SPO Influence Weight is not significant;
- (c) SPO Influence Weight has the lower mean.

## Setting
- Config `PAPER_CONFIGS["table1_shortest_path"]` from `rcif.configs`.
- Methods from `rcif.experiment.default_methods(cfg, additional=True)`.
- Runner: `rcif.experiment.run_experiment(cfg, seeds=[s], methods=..., verbose=False)`.
- Use one process per seed; run seeds in parallel with at most 8 processes.

## Environments (both required)
- E14: the system Python, `python`, which has gurobipy 14.0.0.
- E13: `D:\DevCache\Temp\claude\s\937997240700\scratchpad\lic13.0.4\Scripts\python.exe`, which has gurobipy 13.0.4 and numpy 1.26.4.

The environments may lack torch or pyepo. If an import fails, provide the smallest shim that lets the authors' code run, and document exactly what you shimmed. If you replace any data-generation function, verify that the "Unweighted" regrets are identical to the unshimmed path on at least 2 seeds, or explain why that check is impossible.

## Runs (seeds 0..199, both environments)
1. **AS_SHIPPED.** Unmodified methods. You need at least: Iterative Exp. Directed, SPO Influence Weight, Unweighted.
2. **VARIANTS.** Read `rcif/methods.py` and the paper text in the repository if present. Find how each method sets the weight applied to validation samples when the validation set is merged into training. Then implement these variants:
   - **V1.** Iterative Exp. Directed and SPO Influence Weight both use validation weight exactly 1.0.
   - **V2.** Both methods use validation weight = the maximum of that method's own final training weights.
   - **V3.** Iterative Exp. Directed with the entering-direction rule changed to the argmin rule as described in the paper's algorithm section, with validation weight as in V2. Pair it with SPO Influence Weight under V2.

   For each variant, report what you changed (file and function) and why it implements the description above.

## Report back
- Raw per-seed CSVs: columns `env, run, seed, method, regret`. Save them under `D:\Hugging Face\NeurIPS 2026 Best Falsification Research\rcif_blind\out\`.
- For each environment, each run, and each seed range (0..99, 100..199, 0..199), report:
  - mean regret per method;
  - the paired difference SPO − RCIF, with its 95% paired-t CI;
  - the two-sided Wilcoxon signed-rank p-value;
  - TOST with a ±0.015 margin.
- Your verdict on criteria (a), (b) and (c) for seeds 0..99 under AS_SHIPPED, for each environment.
- Every deviation, shim, failure or uncertainty.
