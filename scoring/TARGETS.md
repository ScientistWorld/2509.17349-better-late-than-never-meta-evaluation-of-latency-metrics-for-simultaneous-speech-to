# Evaluation Targets

## shortform_pairwise_accuracy

Primary target key: `yaal_accuracy`

This is the main gym target. It measures whether the primary short-form metric ranks systems in the same order as exact true latency on a benchmark that includes degenerate end-of-segment behavior.

Success criterion: `yaal_accuracy` is higher than `al_accuracy`, `laal_accuracy`, `dal_accuracy`, and `ap_accuracy`.

## shortform_filtered_accuracy

Primary target key: `yaal_accuracy`

This is a supporting target. It repeats the short-form comparison after removing systems flagged by the degeneracy diagnostic, so the scorer can distinguish robustness to pathological cases from behavior on ordinary systems.

Success criterion: `yaal_accuracy`, `al_accuracy`, and `laal_accuracy` are all high, with the primary short-form metric remaining competitive.
