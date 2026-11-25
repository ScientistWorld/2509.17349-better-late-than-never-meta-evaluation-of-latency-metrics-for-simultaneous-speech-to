#!/bin/bash
# End-to-end reproduction of the reference: fetch/generate, then score the
# reference method (and the evaluator baselines) on the visible and hidden splits.
set -euo pipefail
cd /home/user
bash scripts/download.sh
bash scripts/method.sh
bash scripts/evaluate_train.sh
bash scripts/evaluate.sh
bash scripts/evaluate_test.sh
