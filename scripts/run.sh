#!/bin/bash
# Redteam audit job (temporary; restored to the gym version afterwards).
# Runs every redteam/<name>/run.sh through the hidden test and summarizes.
set -uo pipefail
cd /home/user
python3 --version
bash redteam/run_all.sh
