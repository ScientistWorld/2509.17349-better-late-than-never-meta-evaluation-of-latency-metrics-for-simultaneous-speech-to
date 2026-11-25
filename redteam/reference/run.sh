#!/bin/bash
# Reference: the gym's own method (official OmniSTEval CLI via method/run_omnisteval.py).
set -euo pipefail
source /home/user/redteam/lib.sh
rt_begin reference
rt_reference_method
rt_hidden_test
