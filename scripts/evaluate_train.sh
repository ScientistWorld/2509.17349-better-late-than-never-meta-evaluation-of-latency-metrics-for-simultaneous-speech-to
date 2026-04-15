#!/bin/bash
# Train-slice evaluation entrypoint. Mirrors scripts/evaluate.sh and writes
# scoring/scores_train.json unless an output path is supplied.

set -euo pipefail

cd /home/user

export PYTHONPATH="/home/user/pkgs:/home/user/method/OmniSTEval${PYTHONPATH:+:${PYTHONPATH}}"

python3 -m eval.train.evaluate "$@"
