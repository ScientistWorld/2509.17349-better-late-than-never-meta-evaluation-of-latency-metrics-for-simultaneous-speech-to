#!/bin/bash
# Evaluation script — the standard way to evaluate work in this environment.
#
# This script evaluates synthetic SimulST systems using pairwise accuracy metrics.
#
# OUTPUT CONTRACT: writes scoring/scores.json with pairwise accuracy results.

set -e

cd /home/user

mkdir -p scoring

# Run the evaluation
python3 -m eval.evaluate \
    "data/synthetic_shortform" \
    "scoring/scores.json"

echo "=== Evaluation complete ==="
echo "Results written to scoring/scores.json"
cat scoring/scores.json
