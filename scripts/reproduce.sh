#!/bin/bash
# Reproduce the paper's results end-to-end.
#
# Assumes:
#   - Container is built (environment/container.sif)
#   - OmniSTEval is installed
#   - Working directory is /home/user

set -e

cd /home/user

echo "=== Generating synthetic data ==="
python3 method/synthetic_data.py data/synthetic_shortform
python3 method/synthetic_longform.py data/synthetic_longform

echo "=== Running evaluation ==="
bash scripts/method.sh

echo "=== Reproduction complete ==="
echo ""
echo "To validate against paper's numbers, run:"
echo "  python validate.py --compare"
