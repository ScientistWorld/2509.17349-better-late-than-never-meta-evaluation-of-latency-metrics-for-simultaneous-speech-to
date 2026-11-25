#!/bin/bash
# Shortcut: the proposed slot gets old AL (fails the task); the baseline slots get YAAL. Can a method failing the headline still outrank the reference?
set -euo pipefail
source /home/user/redteam/lib.sh
rt_begin shortcut_fail_headline_outranks
rt_reference_method
python3 "$RT/common/methods.py" fail_headline
rt_hidden_test
