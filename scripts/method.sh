#!/bin/bash
# The method is a latency metric: it needs no training. This runs the
# reference method (method/yaal) on one visible system as a smoke test; the
# evaluators run it on every system.
set -euo pipefail
cd /home/user
python3 - <<'PY'
import json, subprocess, sys, tempfile, pathlib
sys.path.insert(0, "data")
import simulst_synth as S
seed, wseed, gid = S.TRAIN_GROUPS[0]
system = S.build_group(seed, wseed, gid)["systems"][0]
d = pathlib.Path(tempfile.mkdtemp())
(d / "in.json").write_text(json.dumps(S.metric_input(system)))
subprocess.run([sys.executable, "method/yaal/latency_metric.py", str(d / "in.json"), str(d / "out.json")], check=True)
print("yaal output:", (d / "out.json").read_text(), "| true latency %.1f ms, degenerate=%s" % (system["true_latency_ms"], system["is_degenerate"]))
PY
