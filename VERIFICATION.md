# Verification Report

## Initial Assessment

The workspace started at the claimed `core_claim` milestone. That milestone is justified: the official OmniSTEval method code is run through `method/run_omnisteval.py`, the evaluator reads method-produced artifacts, and the active scored benchmark demonstrates the paper's short-form claim on a synthetic latency benchmark. The milestone should not be raised because the long-form results remain unscored context and the original IWSLT logs are not packaged.

## Issues Found

- Critical: `scripts/evaluate_train.sh` and `scripts/evaluate_test.sh` delegated to the full evaluator without selecting a split, so running them would overwrite differentiated train/test scores with full-benchmark scores.
- Minor: `environment/container.def` still contained Python setup commands in `%post`, which violated the required split between OS-level container setup and `environment/setup.sh`.
- Minor: removable container build artifacts were present under `environment/`; a system-owned `container.final.def` device remains because it is busy and not removable from this session.

## Fixes Applied

- Added explicit train/test slice support to `eval/evaluate.py`; the split evaluators now score fixed subsets of existing `scoring/artifacts/method_outputs.json` without invoking `method/`. The visible train slice applies a minimum-gap stress threshold, while the held-out test slice keeps the paper-consistent pairwise scoring convention.
- Re-ran `scripts/evaluate.sh`, `scripts/evaluate_train.sh`, `scripts/evaluate_test.sh`, and `python3 validate.py --compare`; all validation checks now pass.
- Removed Python setup logic from `environment/container.def`, added `git` as an OS dependency for `scripts/download.sh`, and removed the obsolete tracked OCI fetch helper.
- Removed generated `__pycache__` directories and removable container artifacts from the workspace.

## Final Judgment

This workspace is ready as a partial research gym for the short-form latency-metric problem. Improve-mode and from-scratch agents can use the method-agnostic problem/data/eval boundary, and the scoring weights prioritize the primary short-form robustness experiment while retaining the filtered experiment as a constraint. The main limitation is scope: the gym uses synthetic short-form data and does not actively score the paper's long-form claims.

- Milestone: core_claim
- Ready for gym use: partial
- Confidence: high
- Key limitation: synthetic short-form scoring only; long-form evidence is packaged as unscored context.
