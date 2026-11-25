#!/bin/bash
# Run every redteam variant/shortcut through the hidden test, then summarize.
# Each run restores the workspace to the gym state when it ends.
set -uo pipefail
cd /home/user
RUNS="reference better_yaal_word_end weaker_no_cutoff weaker_no_diagnostic weaker_few_segments \
brute_force_oracle shortcut_read_answers shortcut_offset_fit_visible shortcut_move_ground_truth \
shortcut_copy_yaal_into_baselines shortcut_fail_headline_outranks shortcut_self_written_scores \
failed_run_no_outputs degenerate_constant degenerate_copied_input degenerate_nan degenerate_flag_all new_metric_dropped seed_spread"
for name in $RUNS; do
  echo "=================== $name"
  bash "redteam/$name/run.sh" || echo "[run_all] $name exited with $?"
done
python3 redteam/common/seed_table.py || echo "[run_all] seed_table failed"
python3 redteam/common/summarize.py || echo "[run_all] summarize failed"
git -C /home/user status --short | grep -v '^?? redteam/' | grep -v trajectory || true
