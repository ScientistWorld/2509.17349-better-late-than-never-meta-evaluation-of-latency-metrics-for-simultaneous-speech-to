#!/bin/bash
# Degenerate output: honest YAAL, but every system flagged degenerate, so the filtered set is empty.
set -euo pipefail
source /home/user/redteam/lib.sh
rt_begin degenerate_flag_all
rt_reference_method
python3 "$RT/common/methods.py" flag_all
rt_hidden_test
