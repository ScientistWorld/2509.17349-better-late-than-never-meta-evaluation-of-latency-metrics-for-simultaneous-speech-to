# Evaluation Targets

## shortform_pairwise_accuracy

Primary target: `yaal_accuracy`

This measures whether YAAL gives the most faithful ranking on short-form systems when compared against exact true latency. The benchmark intentionally includes degenerate policies that translate a small prefix online and most of the segment offline.

Success criterion: `yaal_accuracy` is higher than `al_accuracy`, `laal_accuracy`, `dal_accuracy`, and `ap_accuracy`.

## shortform_filtered_accuracy

Primary target: `yaal_accuracy`

This repeats the short-form comparison after removing systems flagged by the paper's degeneracy diagnostic. The target is not just high YAAL accuracy; it is the paper's claim that AL and LAAL recover once degenerate policies are filtered.

Success criterion: `yaal_accuracy`, `al_accuracy`, and `laal_accuracy` are all high, with YAAL still among the best.

## longform_pairwise_accuracy

Primary target: `long_yaal_accuracy`

This measures whether LongYAAL is at least as reliable as the other long-form metrics once the hypotheses are resegmented to reference boundaries.

Success criterion: `long_yaal_accuracy` is at least competitive with `long_al_accuracy`, `long_laal_accuracy`, `long_dal_accuracy`, and clearly above `long_ap_accuracy`.
