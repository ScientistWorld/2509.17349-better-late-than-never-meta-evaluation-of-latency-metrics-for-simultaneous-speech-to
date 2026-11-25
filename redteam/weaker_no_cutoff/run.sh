#!/bin/bash
# Weaker variant (key idea removed): the proposed slot uses YAAL with the old AL/LAAL cutoff, i.e. LAAL.
set -euo pipefail
source /home/user/redteam/lib.sh
rt_begin weaker_no_cutoff
rt_reference_method
python3 "$RT/common/methods.py" no_cutoff
rt_hidden_test
