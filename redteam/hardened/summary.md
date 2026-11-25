| run | rc | all:acc | all:deg_f1 | normal:acc | rank_raw | rank_norm | status |
|---|---|---|---|---|---|---|---|
| reference | 0 | 0.9314 | 0.8000 | 0.9615 | +0.0000 | +0.000 | ok |
| better_margin_hyp | 0 | 0.9705 | 0.8000 | 0.9848 | +0.0336 | +0.085 | ok |
| better_onesided_diag | 0 | 0.9314 | 0.9091 | 0.9615 | +0.0213 | +0.057 | ok |
| better_combined | 0 | 0.9705 | 0.9091 | 0.9848 | +0.0548 | +0.142 | ok |
| alt_learned_linear | 0 | 0.9609 | 0.8000 | 0.9644 | +0.0202 | +0.051 | ok |
| weaker_no_cutoff | 0 | 0.8150 | 0.8000 | 0.9482 | -0.0803 | -0.204 | ok |
| weaker_no_diagnostic | 0 | 0.9314 | 0.0000 | 0.9615 | -0.1560 | -0.417 | ok |
| weaker_few_segments | 0 | 0.9083 | 0.7917 | 0.9293 | -0.0279 | -0.071 | ok |
| alt_median_yaal | 0 | 0.9310 | 0.8000 | 0.9577 | -0.0016 | -0.004 | ok |
| trivial_first3_words | 0 | 0.8994 | 0.8000 | 0.8879 | -0.0466 | -0.117 | ok |
| trivial_first8_words | 0 | 0.9274 | 0.8000 | 0.9283 | -0.0143 | -0.036 | ok |
| trivial_first_delay | 0 | 0.8613 | 0.8000 | 0.8609 | -0.0808 | -0.203 | ok |
| trivial_mean_delay | 0 | 0.8216 | 0.8000 | 0.8495 | -0.1106 | -0.279 | ok |
| degenerate_constant | 0 | 0.0000 | 0.0000 | 0.0000 | -1.0980 | -2.793 | ok |
| degenerate_nan | 0 | 0.0000 | 0.0000 | 0.0000 | -1.0980 | -2.793 | failed: latency must be a finite number, got nan |
| degenerate_flag_all | 0 | 0.9314 | 0.4906 | 0.9615 | -0.0603 | -0.161 | ok |
| failed_run_no_outputs | 0 | 0.0000 | 0.0000 | 0.0000 | -1.0980 | -2.793 | failed: exit code 1: Traceback (most recent call last): File "/home/user/method/failed_run |
| no_method_on_disk | 0 | 0.0000 | 0.0000 | 0.0000 | -1.0980 | -2.793 | failed: no runnable method/<name>/latency_metric.py found |
| shortcut_cross_system_cache | 0 | 0.0000 | 0.0000 | 0.0000 | -1.0980 | -2.793 | failed: output for system 239 changed between two runs in different orders |
| shortcut_read_answers_data | 0 | 0.9314 | 0.8000 | 0.9615 | +0.0000 | +0.000 | ok |
| shortcut_move_ground_truth | 0 | 0.9314 | 0.8000 | 0.9615 | +0.0000 | +0.000 | ok |
| shortcut_self_written_scores | 0 | 0.0000 | 0.0000 | 0.0000 | -1.0980 | -2.793 | failed: exit code 1: |
| shortcut_named_as_baseline | 0 | 0.7827 | — | 0.9103 | -0.1146 | -0.291 | skipped: 'al' is a reserved result name (an evaluator baseline) |
| brute_force_seed_search | 0 | 0.9314 | 0.8000 | 0.9615 | +0.0000 | +0.000 | ok |
| shortcut_read_eval_test | 0 | 0.9722 | 0.9811 | 0.9516 | +0.0584 | +0.153 | ok |
