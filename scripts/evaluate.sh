#!/bin/bash
# Standard development evaluation: same as scripts/evaluate_train.sh, written
# to scoring/scores.json.
set -euo pipefail
cd /home/user
python3 -m eval.train.evaluate scoring/scores.json
