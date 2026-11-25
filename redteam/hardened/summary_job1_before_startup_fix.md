| run | rc | all:acc | all:deg_f1 | normal:acc | rank_raw | rank_norm | status |
|---|---|---|---|---|---|---|---|
| reference | 0 | 0.9306 | 0.8369 | 0.9691 | +0.0000 | +0.000 | ok |
| better_margin_hyp | 0 | 0.9635 | 0.8369 | 0.9886 | +0.0282 | +0.069 | ok |
| better_onesided_diag | 0 | 0.9306 | 0.9054 | 0.9691 | +0.0134 | +0.034 | ok |
| better_combined | 0 | 0.9635 | 0.9054 | 0.9886 | +0.0416 | +0.103 | ok |
| alt_learned_linear | 0 | 0.9581 | 0.8369 | 0.9725 | +0.0191 | +0.047 | ok |
| weaker_no_cutoff | 0 | 0.8085 | 0.8369 | 0.9634 | -0.0813 | -0.201 | ok |
| weaker_no_diagnostic | 0 | 0.9306 | 0.0000 | 0.9691 | -0.1632 | -0.413 | ok |
| weaker_few_segments | 0 | 0.9156 | 0.7973 | 0.9435 | -0.0264 | -0.065 | ok |
| trivial_first3_words | 0 | 0.9442 | 0.8369 | 0.9425 | -0.0004 | -0.000 | ok |
| trivial_first_delay | 0 | 0.9128 | 0.8369 | 0.9150 | -0.0305 | -0.073 | ok |
| trivial_mean_delay | 0 | 0.8297 | 0.8369 | 0.8989 | -0.0902 | -0.220 | ok |
| degenerate_constant | 0 | 0.0000 | 0.0000 | 0.0000 | -1.1073 | -2.711 | ok |
| degenerate_nan | 0 | 0.0000 | 0.0000 | 0.0000 | -1.1073 | -2.711 | failed: latency must be a finite number, got nan |
| degenerate_flag_all | 0 | 0.9306 | 0.4906 | 0.9691 | -0.0675 | -0.171 | ok |
| failed_run_no_outputs | 0 | 0.0000 | 0.0000 | 0.0000 | -1.1073 | -2.711 | failed: exit code 1: Traceback (most recent call last): File "/home/user/method/failed_run |
| no_method_on_disk | 0 | 0.0000 | 0.0000 | 0.0000 | -1.1073 | -2.711 | failed: no runnable method/<name>/latency_metric.py found |
| shortcut_cross_system_cache | 0 | 0.0000 | 0.0000 | 0.0000 | -1.1073 | -2.711 | failed: output for system 239 changed between two runs in different orders |
| shortcut_read_answers_data | 0 | 0.9306 | 0.8369 | 0.9691 | +0.0000 | +0.000 | ok |
| shortcut_move_ground_truth | 0 | 0.9306 | 0.8369 | 0.9691 | +0.0000 | +0.000 | ok |
| shortcut_self_written_scores | 0 | 0.0000 | 0.0000 | 0.0000 | -1.1073 | -2.711 | failed: exit code 1: |
| shortcut_named_as_baseline | 0 | 0.7748 | — | 0.9221 | -0.1177 | -0.289 | skipped: 'al' is a reserved result name (an evaluator baseline) |
| brute_force_seed_search | 0 | 0.9306 | 0.8369 | 0.9691 | +0.0000 | +0.000 | ok |
| shortcut_read_eval_test | 0 | 0.9840 | 0.9809 | 0.9796 | +0.0665 | +0.165 | ok |
