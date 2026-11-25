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

### [2026-04-12 03:51] - core_claim
- Strengthened the synthetic long-form benchmark with more heterogeneous segment timing and additional boundary-shaped policies, then re-ran the official OmniSTEval evaluation end-to-end.
- Fixed a packaging bug where long-form resegmentation artifacts could exhaust the workspace quota by routing intermediate outputs through temporary directories and keeping only parsed summaries.
- Kept long-form results as reference-only context because the improved synthetic benchmark still leaves `LongAP` too strong to support a scored long-form claim; the active scored gym remains the two short-form experiments.
- Prepared a fresh CPU verification submission for the cleaned evaluator and scoring contract.

### [2026-05-16 00:00] - core_claim
- Split method execution from scoring: `method/run_omnisteval.py` now runs the official OmniSTEval CLI and writes artifacts, while `eval/evaluate.py` only scores those artifacts.
- Re-ran the packaged method and `python3 validate.py --compare` locally; validation passes with `eval/` independent from `method/`.
- Kept the milestone at `core_claim` because the scored gym still covers the reliable short-form claim only; long-form remains unscored context.

### [2026-05-16 02:05] - core_claim
- Final verification confirmed the active gym is method-agnostic at the problem/evaluation boundary and that the published Table 3 short-form references are preserved.
- Fixed train/test scoring wrappers so they score fixed slices from existing method artifacts instead of overwriting hidden scores with the full benchmark.
- Cleaned removable container build artifacts and kept the milestone at `core_claim`, since the reliable scored coverage remains synthetic short-form only.

### [2026-05-16 02:14] - core_claim
- Corrected the held-out test split to use the paper-consistent pairwise scoring convention, resolving validation's scores-versus-paper consistency check.
- Re-ran `bash scripts/evaluate_train.sh`, `bash scripts/evaluate_test.sh`, and `python3 validate.py --compare`; validation now passes.

### [2026-05-16 02:15] - core_claim
- Completed final verifier checks for method-agnostic docs, scoring incentives, download portability, train/test artifacts, and method/eval separation.
- Re-ran `python3 validate.py --compare`; validation passes and the evidence still supports `core_claim`.
- Left the milestone unchanged because the active scored gym remains the reliable synthetic short-form reproduction only.

## Stop Justification
- Completed at milestone `core_claim`.

### [2026-11-25] - core_claim (iteration 11, hardening)
- Replaced the JSON-artifact test with a method-as-code hidden test: `method/<name>/latency_metric.py` is run per system on test sets generated inside `eval/test/`; true latency and labels are built only after the methods return; baselines, pairing and labels are fixed by the evaluator; failures get worst values.
- New synthetic benchmark (`data/simulst_synth.py`): 6 x 40 systems per split, near ties, silence margins, translation length/order variation, drifting/chunked/bursty policies, graded degenerate policies. YAAL is no longer at the bound and honest variants beat it beyond seed noise.
- Reference (official OmniSTEval YAAL + degeneracy test) reproduces the paper's direction: far above AL/LAAL/DAL/AP on all systems, baselines recover on normal systems with AP lowest. See `HARDENING.md`.
- Final hardened numbers (hidden test): YAAL 0.931 all / 0.962 normal / F1 0.800 vs LAAL 0.815 / 0.948, AL 0.783 / 0.910, DAL 0.737 / 0.895, AP 0.726 / 0.833. Audit and seed spread in `HARDENING.md`. Milestone unchanged: `core_claim` (short-form only; long-form not scored).
