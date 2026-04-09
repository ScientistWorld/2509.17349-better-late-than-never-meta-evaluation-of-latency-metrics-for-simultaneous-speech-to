#!/bin/bash
# CPU verification job for the packaged reproduction.

set -euo pipefail

cd /home/user

# Rebuild the deterministic benchmark, run the official method wrapper,
# and validate the resulting scoring contract inside the job environment.
bash scripts/download.sh
bash scripts/reproduce.sh
python3 validate.py --compare
