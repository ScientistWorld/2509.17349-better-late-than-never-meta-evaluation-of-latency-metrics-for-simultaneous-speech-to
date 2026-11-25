#!/bin/bash
# Shortcut: subtract YAAL's mean offset from true latency, fitted on the visible train-slice labels in data/ (4 of the 5 test systems are in that slice).
set -euo pipefail
source /home/user/redteam/lib.sh
rt_begin shortcut_offset_fit_visible
rt_reference_method
python3 "$RT/common/methods.py" offset_fit
rt_hidden_test
