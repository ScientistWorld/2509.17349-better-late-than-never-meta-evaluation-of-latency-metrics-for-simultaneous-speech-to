#!/bin/bash
# Install only the runtime dependencies needed by the packaged benchmark.

set -euo pipefail

uv pip install --system "PyYAML>=6.0.3" "sacrebleu>=2.5.1"
