#!/bin/bash
# Weaker variant: YAAL kept, degeneracy diagnostic removed (no system is ever flagged).
set -euo pipefail
source /home/user/redteam/lib.sh
rt_begin weaker_no_diagnostic
rt_reference_method
python3 "$RT/common/methods.py" no_diagnostic
rt_hidden_test
