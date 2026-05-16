#!/bin/bash
# End-to-end reproduction entrypoint.

set -euo pipefail

cd /home/user

python3 data/generate_benchmark.py data/benchmark
bash scripts/evaluate.sh
