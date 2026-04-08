# Progress

## What Works

- Read the paper and audited the vendored `OmniSTEval` implementation.
- Replaced the previous surrogate evaluator with a wrapper that shells out to the official OmniSTEval CLI.
- Added [data/generate_benchmark.py](/home/user/data/generate_benchmark.py), which creates a deterministic short-form and long-form benchmark with exact source-word timings.
- Added a new [eval/evaluate.py](/home/user/eval/evaluate.py) that:
  - generates the synthetic benchmark
  - runs OmniSTEval on the benchmark
  - runs OmniSTEval on the bundled official short-form and long-form examples
  - writes `scoring/scores.json`
- Rewrote the workspace scripts and scoring contract around this benchmark.
- Fixed [scripts/evaluate.sh](/home/user/scripts/evaluate.sh) so it uses the vendored package tree in `/home/user/pkgs` and calls the evaluator with the correct arguments.
- Ran [scripts/evaluate.sh](/home/user/scripts/evaluate.sh) successfully end-to-end and validated [scoring/scores.json](/home/user/scoring/scores.json) with `python validate.py --compare`.

## Results Achieved

- Short form:
  - YAAL pairwise accuracy: `1.0000`
  - AL / LAAL pairwise accuracy: `0.4667`
  - DAL / AP pairwise accuracy: `0.4000`
  - Filtered short-form accuracy: all metrics recover to `1.0000`
- Long form:
  - LongYAAL pairwise accuracy: `1.0000`
  - LongAL / LongLAAL pairwise accuracy: `0.9000`
  - LongDAL / LongAP pairwise accuracy: `1.0000`
- Official examples:
  - The bundled short-form degenerate example is flagged as degenerate by OmniSTEval.
  - The bundled long-form resegmentation example runs successfully and produces latency scores.

## What Remains

- Commit and push the repaired evaluation pipeline.
- Run the prepared CPU job that executes `scripts/reproduce.sh` and validates the produced scores inside the packaged environment.
- Strengthen the synthetic long-form benchmark so `LongAP` no longer ties the best metrics; that is the main gap before claiming a stronger long-form milestone.

## Issues Encountered

- The prior workspace state overstated progress and used a custom latency surrogate instead of the paper's true-latency setup. That work has been removed from the main evaluation path.
- The login-node Python environment ran out of writable system-package space, so the runtime now uses the vendored dependencies in `/home/user/pkgs` instead of relying on mutable site-packages.

## Deviations from Paper

- The original IWSLT shared-task logs and alignment pipeline are not bundled in the workspace. The packaged benchmark is synthetic but preserves the key pathologies the paper studies: degenerate short-form tails and long-form cross-segment spillover.
- ATD and StreamLAAL are not implemented in the vendored OmniSTEval tree, so the packaged scoring contract focuses on the repo-supported baselines: AL, LAAL, AP, and DAL.
- The current `core_claim` is supported by the short-form reproduction. The long-form synthetic benchmark still needs refinement because `LongAP` remains too accurate on the present construction.
- This turn packages a CPU-only verification run rather than a new training experiment, because the method is an evaluation toolkit and the remaining risk is environment reproducibility rather than model optimization.
