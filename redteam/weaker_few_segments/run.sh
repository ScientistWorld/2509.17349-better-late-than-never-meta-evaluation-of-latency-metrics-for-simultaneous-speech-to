#!/bin/bash
# Weaker variant: every metric and the diagnostic computed from only the first 8 of 72 segments per system.
set -euo pipefail
source /home/user/redteam/lib.sh
rt_begin weaker_few_segments
rt_reference_method
python3 "$RT/common/methods.py" few_segments
rt_hidden_test
