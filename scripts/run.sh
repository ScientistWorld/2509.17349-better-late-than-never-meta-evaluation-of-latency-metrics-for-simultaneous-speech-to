#!/bin/bash
# CPU job entrypoint for the reproduction.

set -euo pipefail

cd /home/user

bash scripts/reproduce.sh
python3 validate.py --compare
