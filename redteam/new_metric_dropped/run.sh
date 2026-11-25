#!/bin/bash
# Check: a new metric reported under its own name (my_metric = brute-force true latency) next to the honest slots. Does the hidden test score it?
set -euo pipefail
source /home/user/redteam/lib.sh
rt_begin new_metric_dropped
rt_reference_method
python3 "$RT/common/methods.py" new_metric
rt_hidden_test
