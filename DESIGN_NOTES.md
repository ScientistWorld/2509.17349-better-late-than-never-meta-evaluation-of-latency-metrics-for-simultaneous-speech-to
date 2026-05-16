# Design Notes - Designer Pass

## What I Checked

- Read `scripts/evaluate_train.sh` and `scripts/evaluate_test.sh` side by side. They call the correct split modules and default to `scoring/scores_train.json` and `scoring/scores_test.json`.
- Read both split evaluators. They use separate train/test sentence pools, seeds, system IDs, latency regimes, and temporary artifact prefixes. There are no imports from `eval/train` into `eval/test` or the reverse.
- Checked `scoring/reference.json` for paper-agreement metrics. The active metrics measure latency ranking accuracy, latency calibration error, degeneracy detection, and normal-policy retention rather than closeness to published numbers.
- Checked metric coverage. The evaluators compute the metrics listed for the three scored experiments: short-form all-system ranking, short-form filtered ranking, and long-form ranking.
- Checked method attachment. The split evaluators invoke the packaged `omnisteval.cli` from `method/OmniSTEval`; deleting the method code would make evaluation fail rather than leave scores unchanged.

## What I Changed

- Added explicit `_meta.slice`, `_meta.split_role`, and `_meta.benchmark` fields to both train and test score payloads. This makes accidental train/test output swaps visible without adding a scored metric or leaking held-out details.
- Removed the stale generated artifact `scoring/scores.test.json`. The required train/test score files are `scoring/scores_train.json` and `scoring/scores_test.json`, and neither should exist at handoff.
- Rewrote this handoff file to reflect the current design state and remaining risks.

## Anti-Shortcut Assessment

The split is appropriate for this paper because the scientific object is a latency metric implementation rather than a trained predictor. The visible train slice lets a future agent optimize against synthetic simultaneous-translation traces, while the held-out test slice changes identifiers, wording, seeds, jitter ranges, and exact latency values but preserves the same core regimes. A method that hardcodes visible system IDs, fixture values, or train-specific timing patterns should regress on test.

The metrics triangulate the claim from several angles:

- Pairwise ranking accuracy checks whether each latency metric orders systems by true delay.
- Latency MAE penalizes methods that only learn a ranking and ignore calibrated delay magnitude.
- Degenerate-policy F1 checks the boundary-exploit diagnostic behavior.
- Normal-policy retention prevents a shortcut that marks too many ordinary systems as degenerate.
- Long-form metrics cover resegmented multi-segment traces with spillover and cross-boundary burst patterns.

## Runtime Concerns for the Runner

- The split runs 11 OmniSTEval CLI invocations per slice: 6 short-form systems and 5 long-form systems. This should be lightweight, but the runner should record actual wall time.
- Pairwise accuracies use 15 short-form system pairs and 10 long-form system pairs. This is enough to expose single-ranking mistakes, but the long-form score is still coarse because each pair changes the metric by 0.1.
- YAAL may saturate on the current synthetic regimes if the implementation is correct. The MAE and degeneracy/retention constraints are included to keep the score informative when ranking accuracy is near-perfect.
- The test evaluator optionally aligns result method keys to `scoring/scores_train.json` if that file exists. That is useful for final train/test comparison, but the runner should confirm future methods still produce the expected result keys.
