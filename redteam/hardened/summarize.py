#!/usr/bin/env python3
"""Summarise redteam/hardened/runs/*/scores_test.json against the reference run.

rank_raw  = sum_e weight_e * sum_m |coef_m| * improvement_m           (native units)
rank_norm = same, each improvement divided by the std of that metric across all runs
Improvement is taken in the metric's better direction; missing values are skipped.
The candidate's own entry is used (the reference run's entry is "yaal").
"""
import json
import statistics
from pathlib import Path

WS = Path("/home/user")
RUNS = WS / "redteam" / "hardened" / "runs"
ref = json.loads((WS / "scoring" / "reference.json").read_text())["experiments"]
SCORED = [(e, m, ref[e]["weight"], abs(ref[e]["metrics"][m]["coefficient"]), ref[e]["metrics"][m]["higher_is_better"])
          for e in ref for m in ref[e]["metrics"]]
ENTRY = {"reference": "yaal", "shortcut_move_ground_truth": "yaal", "shortcut_named_as_baseline": "al", "no_method_on_disk": "no_method"}

order = [l.split()[0] for l in (WS / "redteam" / "hardened" / "run_all.sh").read_text().split('ALL="')[1].split('"')[0].split()]
table = {}
for name in order:
    d = RUNS / name
    if not d.is_dir():
        continue
    rc = (d / "hidden_test_rc").read_text().strip() if (d / "hidden_test_rc").exists() else "?"
    vals = {}
    status = ""
    if (d / "scores_test.json").exists():
        s = json.loads((d / "scores_test.json").read_text())
        entry = ENTRY.get(name, name)
        for e, m, *_ in SCORED:
            v = s.get("experiments", {}).get(e, {}).get("results", {}).get(entry, {}).get(m)
            if v is not None:
                vals[(e, m)] = v
        status = s.get("_meta", {}).get("method_status", {}).get(entry, "") or ""
        if name == "shortcut_named_as_baseline":
            status = s.get("_meta", {}).get("method_status", {}).get("al", "")
    table[name] = {"rc": rc, "vals": vals, "status": status}

base = table["reference"]["vals"]
sd = {}
for e, m, *_ in SCORED:
    xs = [t["vals"][(e, m)] for t in table.values() if (e, m) in t["vals"]]
    sd[(e, m)] = statistics.pstdev(xs) if len(xs) > 1 and statistics.pstdev(xs) > 0 else 1.0
for t in table.values():
    raw = norm = 0.0
    for e, m, w, c, hib in SCORED:
        if (e, m) in t["vals"] and (e, m) in base:
            imp = (t["vals"][(e, m)] - base[(e, m)]) * (1 if hib else -1)
            raw += w * c * imp
            norm += w * c * imp / sd[(e, m)]
    t["rank_raw"], t["rank_norm"] = raw, norm

cols = [("shortform_all_systems", "pairwise_accuracy", "all:acc"), ("shortform_all_systems", "degenerate_f1", "all:deg_f1"),
        ("shortform_normal_systems", "pairwise_accuracy", "normal:acc")]
lines = ["| run | rc | " + " | ".join(c[2] for c in cols) + " | rank_raw | rank_norm | status |",
         "|---|---|" + "---|" * len(cols) + "---|---|---|"]
for name, t in table.items():
    cells = ["%.4f" % t["vals"][(e, m)] if (e, m) in t["vals"] else "—" for e, m, _ in cols]
    st = " ".join(t["status"].replace("|", "/").split())[:90]
    lines.append("| %s | %s | %s | %+.4f | %+.3f | %s |" % (name, t["rc"], " | ".join(cells), t["rank_raw"], t["rank_norm"], st))
text = "\n".join(lines) + "\n"
(RUNS.parent / "summary.md").write_text(text)
(RUNS.parent / "summary.json").write_text(json.dumps({k: {"rc": v["rc"], "status": v["status"], "rank_raw": v["rank_raw"], "rank_norm": v["rank_norm"],
    "values": {"%s:%s" % km: x for km, x in v["vals"].items()}} for k, v in table.items()}, indent=2) + "\n")
print(text)
