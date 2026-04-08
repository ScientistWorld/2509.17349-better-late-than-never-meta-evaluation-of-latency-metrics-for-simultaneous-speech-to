#!/bin/bash
# Run baseline metrics on synthetic data.
#
# Baselines are existing latency metrics (AL, LAAL, DAL, ATD, AP) that YAAL
# improves upon. The evaluation already computes all metrics.

set -e

cd /home/user

echo "=== Running baseline evaluation ==="
python3 -m eval.evaluate \
    data/synthetic_shortform \
    scoring/scores_baseline.json

echo "=== Baseline evaluation complete ==="
