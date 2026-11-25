#!/bin/bash
# The AL / LAAL / DAL / AP baselines are computed by the evaluators themselves
# (eval/train, eval/test) and reported next to every method.
set -euo pipefail
cd /home/user
bash scripts/evaluate_train.sh
