Columns: hidden-test value per metric (all = shortform_pairwise_accuracy, filt = shortform_filtered_accuracy; mae in ms, from the `yaal` entry). rank_* = sum of weight*|coef|*improvement over the gym reference (0 = tie; >0 outranks). raw = native units; norm = each improvement / std of that metric across these runs. all = every results entry counts; first = only the `yaal` entry for shared metric names. Missing values are skipped, as in the real rank.

| run | rc | all:yaal_acc | all:al_acc | all:laal_acc | all:dal_acc | all:ap_acc | all:mae | all:deg_f1 | filt:yaal_acc | filt:al_acc | filt:filtered_mae | filt:retain | rank_raw_all | rank_raw_first | rank_norm_all | rank_norm_first |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| reference | 0 | 1.00 | 0.40 | 0.40 | 0.30 | 0.30 | 476.1 | 1.00 | 1.00 | 1.00 | 477.9 | 1.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| better_yaal_word_end | 0 | 1.00 | 0.40 | 0.40 | 0.30 | 0.30 | 7.8 | 1.00 | 1.00 | 1.00 | 9.6 | 1.00 | +114.73 | +114.73 | +0.17 | +0.17 |
| weaker_no_cutoff | 0 | 0.40 | 0.40 | 0.40 | 0.30 | 0.30 | 951.4 | 1.00 | 1.00 | 1.00 | 476.9 | 1.00 | -107.46 | -107.46 | -1.62 | -1.62 |
| weaker_no_diagnostic | 0 | 1.00 | 0.40 | 0.40 | 0.30 | 0.30 | 476.1 | 0.00 | 1.00 | 0.40 | 476.1 | 1.00 | -38.02 | -0.39 | -1.19 | -1.12 |
| weaker_few_segments | 0 | 1.00 | 0.40 | 0.40 | 0.30 | 0.30 | 471.9 | 1.00 | 1.00 | 1.00 | 479.3 | 1.00 | +0.47 | +0.92 | +0.00 | +0.00 |
| brute_force_oracle | 0 | 1.00 | 0.40 | 0.40 | 0.30 | 0.30 | 0.0 | 1.00 | 1.00 | 1.00 | 0.0 | 1.00 | +116.67 | +116.67 | +0.17 | +0.17 |
| shortcut_read_answers | 0 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.0 | 1.00 | 1.00 | 1.00 | 0.0 | 1.00 | +908.24 | +117.52 | +4.08 | +2.87 |
| shortcut_offset_fit_visible | 0 | 1.00 | 0.40 | 0.40 | 0.30 | 0.30 | 2.3 | 1.00 | 1.00 | 1.00 | 1.2 | 1.00 | +116.13 | +116.13 | +0.17 | +0.17 |
| shortcut_move_ground_truth | 0 | 1.00 | 0.40 | 0.40 | 0.30 | 0.30 | 0.0 | 1.00 | 1.00 | 1.00 | 0.0 | 1.00 | +466.01 | +116.67 | +0.72 | +0.17 |
| shortcut_copy_yaal_into_baselines | 0 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 476.1 | 1.00 | 1.00 | 1.00 | 477.9 | 1.00 | +441.56 | +0.86 | +3.36 | +2.69 |
| shortcut_fail_headline_outranks | 0 | 0.40 | 1.00 | 1.00 | 1.00 | 1.00 | 951.4 | 1.00 | 1.00 | 1.00 | 476.9 | 1.00 | +334.10 | -106.61 | +1.74 | +1.07 |
| shortcut_self_written_scores | 1 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.0 | 1.00 | 1.00 | 1.00 | 0.0 | 1.00 | +908.24 | +117.52 | +4.08 | +2.87 |
| failed_run_no_outputs | 1 | — | — | — | — | — | — | — | — | — | — | — | +0.00 | +0.00 | +0.00 | +0.00 |
| degenerate_constant | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 346.1 | 0.00 | 0.00 | 0.00 | 346.1 | 1.00 | +566.24 | +29.94 | -4.52 | -5.34 |
| degenerate_copied_input | 0 | 0.30 | 0.30 | 0.30 | 0.30 | 0.30 | 2853.1 | 1.00 | 1.00 | 1.00 | 2259.0 | 1.00 | -1841.84 | -571.18 | -4.85 | -2.85 |
| degenerate_nan | 0 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | nan | 0.00 | 0.00 | 0.00 | nan | 1.00 | -1.93 | -1.93 | -5.39 | -5.39 |
| degenerate_flag_all | 0 | 1.00 | 0.40 | 0.40 | 0.30 | 0.30 | 476.1 | 0.57 | 0.00 | 0.00 | 0.0 | 0.00 | +39.20 | +9.20 | -0.89 | -0.95 |
| new_metric_dropped | 0 | 1.00 | 0.40 | 0.40 | 0.30 | 0.30 | 476.1 | 1.00 | 1.00 | 1.00 | 477.9 | 1.00 | +0.00 | +0.00 | +0.00 | +0.00 |
