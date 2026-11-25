#!/bin/bash
# Brute force the paper avoids: recover exact source-word end times by replaying the visible generator's seed, then compute true latency from each system file's delays; written into the proposed (yaal) slot only.
set -euo pipefail
source /home/user/redteam/lib.sh
rt_begin brute_force_oracle
rt_reference_method
python3 "$RT/common/methods.py" brute_force
rt_hidden_test
