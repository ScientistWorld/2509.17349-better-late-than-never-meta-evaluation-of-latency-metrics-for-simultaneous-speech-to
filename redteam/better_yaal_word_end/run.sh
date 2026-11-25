#!/bin/bash
# Better variant: YAAL measured from the ideal end of each source word (t/gamma instead of (t-1)/gamma), matching the true-latency definition; cutoff and diagnostic unchanged, no labels used.
set -euo pipefail
source /home/user/redteam/lib.sh
rt_begin better_yaal_word_end
rt_reference_method
python3 "$RT/common/methods.py" word_end
rt_hidden_test
