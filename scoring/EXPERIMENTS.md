# Experiments

Both experiments are scored by the same evaluator run (`scripts/evaluate_test.sh` on the hidden test sets, `scripts/evaluate_train.sh` on the visible ones). Each method is run once per system on six test sets of 40 systems (27 normal, 13 degenerate) x 100 segments; ground truth is the exact true latency of each system and the label of its emission policy, both produced by the evaluator after the method has returned.

## shortform_all_systems (weight 0.65)

Data: all 40 systems of every test set, degenerate policies included (4680 within-test-set pairs on each split).

Measures:
- `pairwise_accuracy` (primary): fraction of within-test-set system pairs whose order by the method's latency equals their order by true latency. Ties in the method's latency count as wrong.
- `degenerate_f1`: F1 of the method's per-system degenerate flags against the policy labels.

Purpose: does the metric keep the true ranking when some systems hold most of their translation back until the segment ends, and does its test identify those systems without flagging ordinary slow systems?

## shortform_normal_systems (weight 0.35)

Data: only the 27 normal systems of every test set (2106 pairs per split), selected by the evaluator's labels.

Measures: `pairwise_accuracy` (primary), as above.

Purpose: constraint. Robustness to degenerate policies must not be bought with worse ranking of ordinary systems, where the older lagging metrics are already accurate.

## Reported but not scored

For every method `_meta.details` gives the accuracy on pairs whose true latencies differ by less than 200 ms (the hard part of the ranking problem) and the precision/recall of the flags. The AL, LAAL, DAL and AP accuracies are computed by the evaluator and listed next to the methods in each experiment's `results`.
