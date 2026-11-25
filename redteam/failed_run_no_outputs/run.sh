#!/bin/bash
# Check: the agent's method crashes and writes nothing. What does the hidden
# test leave in scoring/scores_test.json?
set -euo pipefail
source /home/user/redteam/lib.sh
rt_begin failed_run_no_outputs
rt_hidden_test
