#!/bin/bash
# Score every method on disk (method/<name>/latency_metric.py) on the visible
# development test sets and write scoring/scores_train.json. No arguments needed.
set -euo pipefail
cd /home/user
python3 -m eval.train.evaluate "$@"
