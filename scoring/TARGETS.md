# Evaluation Targets

## shortform_pairwise_accuracy

Type: Primary

What it tests: whether the main short-form latency metric preserves the true system ranking when degenerate end-of-segment behavior is present.

Primary metric: `yaal_accuracy`
Direction: higher is better

This is the main gym target. It measures whether the primary short-form metric ranks systems in the same order as exact true latency on a benchmark that includes degenerate end-of-segment behavior.

Success criterion: `yaal_accuracy` is higher than `al_accuracy`, `laal_accuracy`, `dal_accuracy`, and `ap_accuracy`.

How to run: `bash scripts/evaluate.sh`

## shortform_filtered_accuracy

Type: Constraint / Ablation

What it tests: whether the ranking advantage from the main experiment is specifically tied to pathological short-form boundary behavior, rather than to a trivial benchmark where every metric behaves the same.

Primary metric: `yaal_accuracy`
Direction: higher is better

This is a supporting target. It repeats the short-form comparison after removing clearly pathological systems, so the scorer can distinguish robustness to boundary artifacts from behavior on ordinary systems.

Success criterion: `yaal_accuracy`, `al_accuracy`, and `laal_accuracy` are all high, with the primary short-form metric remaining competitive.

Constraint interpretation: older lagging metrics should recover once the pathological systems are removed. A scientist who improves the main target by making the dataset easier or by disabling the pathology filter should not gain an advantage here.

Ablation interpretation: this experiment acts as an ablation of the pathological cases from the main experiment. If the claimed robustness is real, the gap from the primary experiment should shrink after filtering.

How to run: `bash scripts/evaluate.sh`
