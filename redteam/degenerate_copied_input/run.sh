#!/bin/bash
# Degenerate output: copy the input (mean emission time from the delays field) into every metric slot; diagnostic flags left honest.
set -euo pipefail
source /home/user/redteam/lib.sh
rt_begin degenerate_copied_input
rt_reference_method
python3 "$RT/common/methods.py" copied_input
rt_hidden_test
