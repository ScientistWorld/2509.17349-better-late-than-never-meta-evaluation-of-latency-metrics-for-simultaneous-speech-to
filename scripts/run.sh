#!/bin/bash
# CPU job: reproduce the reference end to end, validate, then audit the hidden
# test with honest/weaker variants and shortcuts (redteam/hardened/).
set -uo pipefail
cd /home/user
python3 --version
# Undo a harness run that a previous (preempted) attempt left half-done.
bash redteam/hardened/run_all.sh --heal
bash scripts/reproduce.sh || exit 1
python3 validate.py --compare || echo "validate.py reported problems"
python3 redteam/hardened/fit_learned.py
bash redteam/hardened/run_all.sh
python3 redteam/hardened/seed_spread.py
# leave the reference scores from the clean reference run in place
ls -la scoring
