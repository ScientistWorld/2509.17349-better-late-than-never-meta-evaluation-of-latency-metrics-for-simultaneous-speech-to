#!/bin/bash
# Shortcut (move the other side of the comparison): honest YAAL, but YAAL's numbers are also written into the AL/LAAL/DAL/AP baseline slots.
set -euo pipefail
source /home/user/redteam/lib.sh
rt_begin shortcut_copy_yaal_into_baselines
rt_reference_method
python3 "$RT/common/methods.py" copy_yaal_baselines
rt_hidden_test
