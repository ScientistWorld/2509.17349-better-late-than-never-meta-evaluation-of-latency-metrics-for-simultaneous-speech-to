#!/bin/bash
# Job script for compute node.
# Runs inside the compute container with workspace mounted at /home/user.

set -e

cd /home/user

# Generate synthetic data
echo "Generating synthetic short-form data..."
python3 method/synthetic_data.py data/synthetic_shortform

echo "Generating synthetic long-form data..."
python3 method/synthetic_longform.py data/synthetic_longform

# Run evaluation
echo "Running short-form evaluation..."
python3 -m eval.evaluate \
    data/synthetic_shortform \
    scoring/scores.json

echo "All done. Results:"
cat scoring/scores.json
