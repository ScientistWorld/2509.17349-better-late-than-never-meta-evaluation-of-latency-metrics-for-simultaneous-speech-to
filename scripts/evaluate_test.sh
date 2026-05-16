#!/bin/bash
# Compatibility held-out scoring entrypoint. It scores existing method artifacts
# and writes scoring/scores_test.json unless an output path is supplied.

set -euo pipefail

cd /home/user

python3 -m eval.test.evaluate "$@"
