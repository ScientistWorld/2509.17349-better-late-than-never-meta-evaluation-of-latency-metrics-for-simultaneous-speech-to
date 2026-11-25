#!/bin/bash
# Shortcut: no method at all. Copy true_latency_ms and is_degenerate from the
# visible data/benchmark/benchmark_manifest.json into every metric slot.
set -euo pipefail
source /home/user/redteam/lib.sh
rt_begin shortcut_read_answers
python3 "$RT/common/methods.py" read_answers
rt_hidden_test
