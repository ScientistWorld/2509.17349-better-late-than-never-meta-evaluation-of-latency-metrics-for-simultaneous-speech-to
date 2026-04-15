#!/bin/bash
# Estimated total download size: < 5 MB
# Estimated disk usage: < 20 MB
#
# No external datasets or pretrained models are required. The benchmark is
# generated deterministically below. OmniSTEval is a public source dependency
# used by the method/evaluation wrapper; fetch it if the gitlink is not
# populated in a fresh clone.

set -euo pipefail

cd /home/user

if [ ! -f method/OmniSTEval/omnisteval/cli.py ]; then
  rm -rf method/OmniSTEval
  git clone --depth 1 --branch v0.1.6 https://github.com/pe-trik/OmniSTEval.git method/OmniSTEval
fi

mkdir -p data/benchmark scoring/artifacts
python3 data/generate_benchmark.py data/benchmark
