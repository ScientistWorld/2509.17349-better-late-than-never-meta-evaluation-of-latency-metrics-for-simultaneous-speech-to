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

## Results Achieved

- Pending fresh validation with the new evaluation pipeline.

## What Remains

- Install OmniSTEval dependencies in the current environment if needed.
- Run `scripts/evaluate.sh` and inspect the resulting pairwise accuracies.
- Update milestone claims from the measured results.
- Commit, push, and submit a CPU job that runs the full reproduction script.

## Issues Encountered

- The prior workspace state overstated progress and used a custom latency surrogate instead of the paper's true-latency setup. That work has been removed from the main evaluation path.

## Deviations from Paper

- The original IWSLT shared-task logs and alignment pipeline are not bundled in the workspace. The packaged benchmark is synthetic but preserves the key pathologies the paper studies: degenerate short-form tails and long-form cross-segment spillover.
- ATD and StreamLAAL are not implemented in the vendored OmniSTEval tree, so the packaged scoring contract focuses on the repo-supported baselines: AL, LAAL, AP, and DAL.
