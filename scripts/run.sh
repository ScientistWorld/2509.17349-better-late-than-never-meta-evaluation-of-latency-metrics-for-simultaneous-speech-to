#!/bin/bash
# CPU verification job for the packaged reproduction.

set -euo pipefail

cd /home/user

bash scripts/reproduce.sh
python3 validate.py --compare
