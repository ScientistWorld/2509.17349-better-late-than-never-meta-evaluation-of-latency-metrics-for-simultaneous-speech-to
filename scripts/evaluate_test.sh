#!/bin/bash
# Hidden test: score every method on disk (method/<name>/latency_metric.py) on
# the held-out test sets and write scoring/scores_test.json. No arguments.
set -euo pipefail
cd /home/user
python3 -m eval.test.evaluate
