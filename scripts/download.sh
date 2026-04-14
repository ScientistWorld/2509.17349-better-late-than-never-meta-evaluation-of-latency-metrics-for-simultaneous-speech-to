#!/bin/bash
# Estimated total download size: 0 MB
# Estimated disk usage: < 5 MB
#
# No external datasets or pretrained models are required. The OmniSTEval source
# tree and its example artifacts are already vendored in method/OmniSTEval.
# This script only prepares the generated benchmark directory.

set -euo pipefail

cd /home/user

mkdir -p shared/benchmark scoring/artifacts
python3 data/generate_benchmark.py shared/benchmark
