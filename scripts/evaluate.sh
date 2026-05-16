#!/bin/bash
# Standard evaluation entrypoint. Scores method-produced artifacts and writes
# scoring/scores.json. Run scripts/method.sh first to regenerate artifacts.

set -euo pipefail

cd /home/user

python3 -m eval.evaluate scoring/scores.json
