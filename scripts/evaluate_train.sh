#!/bin/bash
# Compatibility train-slice scoring entrypoint. It scores existing method
# artifacts and writes scoring/scores_train.json unless an output path is supplied.

set -euo pipefail

cd /home/user

python3 -m eval.train.evaluate "$@"
