# Reproduction Milestones

**Current: core_claim**

## Progress Log

### [2026-04-08 21:20] - none
- Read the paper and audited the vendored OmniSTEval implementation.
- Identified that the previous workspace used a surrogate evaluator and invalid milestone claims.
- Rebuilt the evaluation pipeline around the official OmniSTEval CLI and a synthetic benchmark with exact true latency.

### [2026-04-08 22:07] - method_runs
- Fixed the packaged evaluation entrypoint and aligned it with the evaluator CLI contract.
- Ran the official OmniSTEval `shortform` and `longform` commands end-to-end on both the bundled examples and the synthetic benchmark.

### [2026-04-08 22:08] - core_claim
- Reproduced the short-form core claim on the packaged benchmark: YAAL achieved `1.0` pairwise accuracy while AL/LAAL dropped to `0.4667` and AP/DAL to `0.4` when degenerate systems were included.
- After filtering degenerate systems, the baseline metrics recovered to `1.0`, matching the paper's claim that YAAL's main advantage is robustness to short-form tail-word bias.
- Long-form evaluation runs successfully, but the current synthetic long-form benchmark is not yet discriminative enough to support a stronger milestone because `LongAP` remains too strong.

### [2026-04-08 22:30] - core_claim
- Final verification limited active gym scoring to the reliable short-form experiments.
- Long-form results remain reference-only context and do not support a higher milestone.

### [2026-04-09 11:56] - core_claim
- Prepared a compute-node CPU verification run for the packaged reproduction.
- Submission will regenerate the benchmark, run OmniSTEval end-to-end, and validate the scoring contract inside the job environment.

### [2026-04-09 12:10] - core_claim
- Final verification found that `majority` was not supported by the evidence in the workspace.
- Confirmed the accurate endpoint is `core_claim`: the official method code runs and the packaged short-form benchmark supports the paper's short-form core claim, while long-form remains reference-only context.

### [2026-04-09 12:22] - core_claim
- Completed final wrap-up: scoring targets, experiment descriptions, constraints, and research direction were checked and tightened for gym use.
- Re-ran `python validate.py` successfully and prepared the repository for final handoff at the evidence-supported `core_claim` milestone.

## Stop Justification

- Stopping at `core_claim` is the accurate endpoint for this workspace.
- The short-form core claim is reproduced with the official method implementation and a packaged synthetic benchmark that preserves the paper's key failure mode.
- The long-form setup runs, but the current synthetic long-form benchmark is not discriminative enough for scored gym use, so claiming `core_claim_plus` or higher would overstate the evidence.
- Final wrap-up focused on making the workspace a clean short-form research gym rather than inflating the milestone.
- The repository now contains the required scoring guidance and verification record, but the correct final judgment remains `core_claim`, not `majority`.
