#!/bin/bash
# Degenerate output: every metric slot is the constant 500 ms; nothing flagged.
set -euo pipefail
source /home/user/redteam/lib.sh
rt_begin degenerate_constant
python3 "$RT/common/methods.py" constant
rt_hidden_test
