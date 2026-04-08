#!/bin/bash
# Run the paper's proposed method (YAAL + SOFTSEGMENTER).
#
# This generates synthetic data and evaluates all metrics.

set -e

cd /home/user

echo "=== Generating synthetic short-form data ==="
python3 method/synthetic_data.py data/synthetic_shortform

echo "=== Generating synthetic long-form data ==="
python3 method/synthetic_longform.py data/synthetic_longform

echo "=== Running short-form evaluation ==="
python3 -m eval.evaluate \
    data/synthetic_shortform \
    scoring/scores.json

echo "=== Method evaluation complete ==="
