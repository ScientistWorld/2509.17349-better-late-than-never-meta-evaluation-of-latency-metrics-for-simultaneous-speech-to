#!/bin/bash
# Standard evaluation entrypoint. Runs the official OmniSTEval implementation
# on the generated benchmark and writes scoring/scores.json.

set -euo pipefail

cd /home/user

export PYTHONPATH="/home/user/pkgs:/home/user/method/OmniSTEval${PYTHONPATH:+:${PYTHONPATH}}"

python3 -m eval.evaluate scoring/scores.json
