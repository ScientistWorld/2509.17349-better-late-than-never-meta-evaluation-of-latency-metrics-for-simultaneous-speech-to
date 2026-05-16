#!/bin/bash
# Run the paper's method as packaged in OmniSTEval, then score its artifacts.

set -euo pipefail

cd /home/user

python3 method/run_omnisteval.py --output scoring/artifacts/method_outputs.json
bash scripts/evaluate.sh
