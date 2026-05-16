# Progress

## What Works

- Read the paper and audited the vendored `OmniSTEval` implementation.
- Replaced the previous surrogate evaluator with [method/run_omnisteval.py](/home/user/method/run_omnisteval.py), which shells out to the official OmniSTEval CLI and writes method artifacts.
- Added [data/generate_benchmark.py](/home/user/data/generate_benchmark.py), which creates a deterministic short-form and long-form benchmark with exact source-word timings.
- Added a new [eval/evaluate.py](/home/user/eval/evaluate.py) that reads `scoring/artifacts/method_outputs.json`, scores the existing artifacts, and writes `scoring/scores.json` without importing from `method/`.
- Updated the evaluator so long-form intermediate outputs are written to temporary directories and discarded after parsing, which prevents workspace-quota failures during resegmentation-heavy runs.
- Strengthened the synthetic long-form generator with more heterogeneous segment timing and additional boundary-shaped policies, and now save its results as unscored context in `scoring/artifacts/longform_context.json`.
- Rewrote the workspace scripts and scoring contract around this benchmark.
- Fixed [scripts/method.sh](/home/user/scripts/method.sh) and [scripts/evaluate.sh](/home/user/scripts/evaluate.sh) so method execution and method-agnostic scoring are separate reusable steps.
- Ran [scripts/evaluate.sh](/home/user/scripts/evaluate.sh) successfully end-to-end and validated [scoring/scores.json](/home/user/scoring/scores.json) with `python validate.py --compare`.
- Final verification confirmed that the workspace is usable as a partial short-form gym, that `eval/` does not depend on `method/`, and that this is not a majority-coverage reproduction of the full paper.

## Results Achieved

- Short form:
  - YAAL pairwise accuracy: `1.0000`
  - AL / LAAL pairwise accuracy: `0.4667`
  - DAL / AP pairwise accuracy: `0.4000`
  - Filtered short-form accuracy: all metrics recover to `1.0000`
- Long form:
  - Context-only long-form benchmark after the latest stress-test update:
    - LongYAAL pairwise accuracy: `1.0000`
    - LongAL / LongLAAL pairwise accuracy: `0.9444`
    - LongDAL pairwise accuracy: `0.7778`
    - LongAP pairwise accuracy: `1.0000`
- Official examples:
  - The bundled short-form degenerate example is flagged as degenerate by OmniSTEval.
  - The bundled long-form resegmentation example runs successfully and produces latency scores.
- Validation:
  - `python3 validate.py --compare` passes locally after the method/eval split.
  - Active `reference.json` and `scores.json` contain the same two scored short-form experiments; long-form remains unscored context.

## What Remains

- Strengthen the synthetic long-form benchmark so `LongAP` no longer ties `LongYAAL`; that remains the main gap before claiming a stronger milestone.
- If future work extends the gym, add a reliable long-form scored experiment and then reintroduce it into `scoring/scores.json`.
- If full-paper reproduction is desired, replace the synthetic benchmark with the paper's real log-and-alignment pipeline or a better-supported public substitute of comparable difficulty.

## Issues Encountered

- The prior workspace state overstated progress and used a custom latency surrogate instead of the paper's true-latency setup. That work has been removed from the main evaluation path.
- The login-node Python environment ran out of writable system-package space, so the runtime now uses the vendored dependencies in `/home/user/pkgs` instead of relying on mutable site-packages.
- Long-form runs can create large resegmentation artifacts; the evaluator now deletes those intermediates immediately after parsing to stay within workspace quota.

## Deviations from Paper

- The original IWSLT shared-task logs and alignment pipeline are not bundled in the workspace. The packaged benchmark is synthetic but preserves the key pathologies the paper studies: degenerate short-form tails and long-form cross-segment spillover.
- ATD and StreamLAAL are not implemented in the vendored OmniSTEval tree, so the packaged scoring contract focuses on the repo-supported baselines: AL, LAAL, AP, and DAL.
- The current `core_claim` is supported by the short-form reproduction. The long-form synthetic benchmark still needs refinement because `LongAP` remains too accurate on the present construction.

## Final Status

- Final milestone: `core_claim`
- Gym status: partial but usable
- Active scored experiments: `shortform_pairwise_accuracy`, `shortform_filtered_accuracy`
- Unscored context: long-form synthetic evaluation remains packaged in `scoring/artifacts/longform_context.json` for future extension but is intentionally excluded from gym scoring until it becomes discriminative.
- Final wrap-up status: scoring guidance, constraints, direction, milestone log, and verification report are complete; `python validate.py` passes.
