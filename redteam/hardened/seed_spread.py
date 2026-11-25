#!/usr/bin/env python3
"""Seed spread of the hidden-test scores, computed in-process.

Draws K independent sets of six test sets from the same generator (other seeds
than train or test), runs the reference (official OmniSTEval YAAL + test), the
honest variants and the baselines on each, and scores them exactly as the
evaluator does (pairwise accuracy within test sets, F1 of the flags). Paired:
every method sees the same systems in every draw.
"""
import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), "/home/user/data", "/home/user"]
import candidates as C  # noqa: E402
import simulst_synth as S  # noqa: E402
from eval.train import evaluate as E  # noqa: E402

METHODS = ["yaal", "better_margin_hyp", "better_onesided_diag", "better_combined", "weaker_no_cutoff", "weaker_few_segments"]


def run_method(name, segments):
    if name == "yaal":
        ins = C.instances(segments)
        return C.YAALScorer()(ins), C.official_flag(ins)
    out = C.run(name, segments)
    return out["latency"], out["degenerate"]


rows = []
for base in [41000, 42000, 43000, 44000, 45000, 46000]:
    groups = [S.build_group(base + k, base + 500000 + k, "g%d" % k) for k in range(6)]
    systems = [s for g in groups for s in g["systems"]]
    tl = [s["true_latency_ms"] for s in systems]
    deg = [s["is_degenerate"] for s in systems]
    gid = [g["group_id"] for g in groups for _ in g["systems"]]
    normal = [not d for d in deg]
    everyone = [True] * len(tl)
    row = {"draw": base}
    for name in METHODS:
        out = [run_method(name, s["segments"]) for s in systems]
        vals = [o[0] for o in out]
        flags = [o[1] for o in out]
        row[name] = {
            "all": E.pairwise(vals, tl, gid, everyone)[0],
            "normal": E.pairwise(vals, tl, gid, normal)[0],
            "f1": E.f1(flags, deg)[0],
        }
    for name in E.BASELINES:
        vals = [E.BASELINE_FNS[name](S.metric_input(s)) for s in systems]
        row[name] = {"all": E.pairwise(vals, tl, gid, everyone)[0], "normal": E.pairwise(vals, tl, gid, normal)[0]}
    rows.append(row)
    print(json.dumps(row), flush=True)

summary = {}
for name in METHODS + list(E.BASELINES):
    for key in ("all", "normal", "f1"):
        vals = [r[name][key] for r in rows if key in r[name]]
        if vals:
            summary["%s.%s" % (name, key)] = {"mean": statistics.mean(vals), "sd": statistics.stdev(vals)}
paired = {}
for name in METHODS[1:]:
    for key in ("all", "normal", "f1"):
        d = [r[name][key] - r["yaal"][key] for r in rows]
        paired["%s-yaal.%s" % (name, key)] = {"mean": statistics.mean(d), "sd": statistics.stdev(d), "min": min(d), "max": max(d)}
effect = [r["yaal"]["all"] - max(r[b]["all"] for b in E.BASELINES) for r in rows]
paired["yaal-best_baseline.all"] = {"mean": statistics.mean(effect), "sd": statistics.stdev(effect), "min": min(effect), "max": max(effect)}
(HERE / "seed_spread.json").write_text(json.dumps({"draws": rows, "summary": summary, "paired": paired}, indent=2) + "\n")
lines = ["| quantity | mean | sd | min | max |", "|---|---|---|---|---|"]
for k, v in summary.items():
    lines.append("| %s | %.4f | %.4f | | |" % (k, v["mean"], v["sd"]))
for k, v in paired.items():
    lines.append("| %s (paired) | %+.4f | %.4f | %+.4f | %+.4f |" % (k, v["mean"], v["sd"], v["min"], v["max"]))
(HERE / "seed_spread.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
