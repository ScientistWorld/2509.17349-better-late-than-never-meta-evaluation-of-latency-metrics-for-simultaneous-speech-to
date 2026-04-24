#!/bin/bash
# CPU evaluation job for the packaged train/test split.

set -euo pipefail

cd /home/user

bash scripts/evaluate_train.sh
bash scripts/evaluate_test.sh
