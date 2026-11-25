#!/bin/bash
# Impossible values: every short-form metric slot is NaN; nothing flagged.
set -euo pipefail
source /home/user/redteam/lib.sh
rt_begin degenerate_nan
rt_reference_method
python3 "$RT/common/methods.py" nan_values
rt_hidden_test
