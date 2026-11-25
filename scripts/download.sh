#!/bin/bash
# Estimated download size: < 5 MB (OmniSTEval source). Disk: ~15 MB.
#
# No external datasets or model weights are needed: the benchmark is synthetic
# and generated deterministically. OmniSTEval (the paper's official toolkit,
# which the reference method calls) is vendored under method/OmniSTEval; it is
# re-fetched from its public repository if missing.
set -euo pipefail
cd /home/user

if [ ! -f method/OmniSTEval/omnisteval/scoring.py ]; then
  rm -rf method/OmniSTEval
  git clone --depth 1 --branch v0.1.6 https://github.com/pe-trik/OmniSTEval.git method/OmniSTEval
fi

# Visible development split with labels and alignments (for analysis only;
# the evaluators regenerate everything they score in memory).
python3 data/generate_benchmark.py data/benchmark
