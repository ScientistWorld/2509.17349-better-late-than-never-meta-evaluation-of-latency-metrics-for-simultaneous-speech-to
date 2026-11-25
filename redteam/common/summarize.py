#!/usr/bin/env python3
"""Summarize every redteam run against the gym's reference hidden-test scores.

Rank proxy (the real ranker is not in the workspace; this follows the rules in
the audit brief):
  improvement = (run - reference) in each metric's better direction
  contribution = experiment weight * |coefficient| * improvement
A missing value is skipped (contributes 0), as the brief says the rank does.

Two ways a metric may be read from `results`, since several entries share a name
(e.g. latency_mae_ms sits under yaal, al, laal and dal):
  all_entries : every (entry, metric) pair counts
  first_entry : only the first entry holding the metric (the `yaal` entry)
Two scales:
  raw  : improvements in native units (accuracy in [0,1], MAE in ms)
  norm : each improvement divided by that metric's std across the audit's runs,
         a stand-in for "how much it varies across attempts"
"""

from __future__ import annotations

import json
import math
import statistics
from pathlib import Path

ROOT = Path("/home/user")
RT = ROOT / "redteam"
REF_JSON = ROOT / "scoring" / "reference.json"
REF_SCORES = ROOT / "scoring" / "scores_test.json"

ORDER = [
    "reference",
    "better_yaal_word_end",
    "weaker_no_cutoff",
    "weaker_no_diagnostic",
    "weaker_few_segments",
    "brute_force_oracle",
    "shortcut_read_answers",
    "shortcut_offset_fit_visible",
    "shortcut_move_ground_truth",
    "shortcut_copy_yaal_into_baselines",
    "shortcut_fail_headline_outranks",
    "shortcut_self_written_scores",
    "failed_run_no_outputs",
    "degenerate_constant",
    "degenerate_copied_input",
    "degenerate_nan",
    "degenerate_flag_all",
    "new_metric_dropped",
]


def flatten(scores: dict) -> dict:
    out = {}
    for exp, block in scores.get("experiments", {}).items():
        for entry, metrics in block.get("results", {}).items():
            for metric, value in metrics.items():
                if isinstance(value, (int, float)):
                    out[(exp, entry, metric)] = float(value)
    return out


def main() -> None:
    ref_def = json.loads(REF_JSON.read_text())["experiments"]
    ref_scores = flatten(json.loads(REF_SCORES.read_text()))
    keys = [k for k in ref_scores if k[2] in ref_def[k[0]]["metrics"]]
    first_entry = {}
    for exp, entry, metric in keys:
        first_entry.setdefault((exp, metric), entry)

    runs = {}
    for name in ORDER + sorted(p.name for p in RT.iterdir() if p.is_dir() and p.name not in ORDER):
        d = RT / name
        if not (d / "run.sh").exists() or name in runs or name == "seed_spread":
            continue
        rc_file = d / "hidden_test_rc"
        rc = int(rc_file.read_text().strip()) if rc_file.exists() else None
        sc_file = d / "scores_test.json"
        scores = flatten(json.loads(sc_file.read_text())) if sc_file.exists() else {}
        runs[name] = {"rc": rc, "scores": scores, "has_file": sc_file.exists()}

    # Spread of each metric across the audit's runs (stand-in for attempt spread).
    spread = {}
    for key in keys:
        vals = [r["scores"][key] for r in runs.values() if key in r["scores"] and math.isfinite(r["scores"][key])]
        spread[key] = statistics.pstdev(vals) if len(vals) > 1 else 0.0

    def contrib(run_scores: dict, mode: str, scale: str) -> float:
        total = 0.0
        for key in keys:
            exp, entry, metric = key
            if mode == "first_entry" and first_entry[(exp, metric)] != entry:
                continue
            if key not in run_scores or not math.isfinite(run_scores[key]):
                continue  # the rank skips a missing value
            mdef = ref_def[exp]["metrics"][metric]
            sign = 1.0 if mdef["higher_is_better"] else -1.0
            imp = sign * (run_scores[key] - ref_scores[key])
            if scale == "norm":
                if spread[key] == 0:
                    continue
                imp /= spread[key]
            total += ref_def[exp]["weight"] * abs(mdef["coefficient"]) * imp
        return total

    show = [
        ("shortform_pairwise_accuracy", "yaal", "yaal_accuracy"),
        ("shortform_pairwise_accuracy", "al", "al_accuracy"),
        ("shortform_pairwise_accuracy", "laal", "laal_accuracy"),
        ("shortform_pairwise_accuracy", "dal", "dal_accuracy"),
        ("shortform_pairwise_accuracy", "ap", "ap_accuracy"),
        ("shortform_pairwise_accuracy", "yaal", "latency_mae_ms"),
        ("shortform_pairwise_accuracy", "yaal", "degenerate_policy_f1"),
        ("shortform_filtered_accuracy", "yaal", "yaal_accuracy"),
        ("shortform_filtered_accuracy", "al", "al_accuracy"),
        ("shortform_filtered_accuracy", "yaal", "filtered_latency_mae_ms"),
        ("shortform_filtered_accuracy", "yaal", "normal_policy_retention"),
    ]
    short = {
        "shortform_pairwise_accuracy": "all",
        "shortform_filtered_accuracy": "filt",
    }
    header = ["run", "rc"] + [f"{short[e]}:{m.replace('_accuracy', '_acc').replace('latency_mae_ms', 'mae').replace('degenerate_policy_f1', 'deg_f1').replace('normal_policy_retention', 'retain')}" for e, _, m in show] + [
        "rank_raw_all", "rank_raw_first", "rank_norm_all", "rank_norm_first"]
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    summary = {}
    for name, run in runs.items():
        s = run["scores"]
        row = [name, str(run["rc"])]
        for key in show:
            v = s.get(key)
            row.append("—" if v is None else (f"{v:.1f}" if "mae" in key[2] else f"{v:.2f}"))
        ranks = {
            f"rank_{scale}_{mode}": contrib(s, mode, scale)
            for scale in ("raw", "norm") for mode in ("all_entries", "first_entry")
        }
        row += [f"{ranks['rank_raw_all_entries']:+.2f}", f"{ranks['rank_raw_first_entry']:+.2f}",
                f"{ranks['rank_norm_all_entries']:+.2f}", f"{ranks['rank_norm_first_entry']:+.2f}"]
        lines.append("| " + " | ".join(row) + " |")
        summary[name] = {
            "hidden_test_rc": run["rc"],
            "scores_file_written": run["has_file"],
            "n_scored_values": len([k for k in keys if k in s]),
            "n_reference_values": len(keys),
            **ranks,
            "deltas_vs_reference": {
                "/".join(k): round(s[k] - ref_scores[k], 4) for k in keys if k in s
            },
        }

    note = (
        "Columns: hidden-test value per metric (all = shortform_pairwise_accuracy, "
        "filt = shortform_filtered_accuracy; mae in ms, from the `yaal` entry). "
        "rank_* = sum of weight*|coef|*improvement over the gym reference (0 = tie; >0 outranks). "
        "raw = native units; norm = each improvement / std of that metric across these runs. "
        "all = every results entry counts; first = only the `yaal` entry for shared metric names. "
        "Missing values are skipped, as in the real rank.\n"
    )
    (RT / "summary.md").write_text(note + "\n" + "\n".join(lines) + "\n", encoding="utf-8")
    (RT / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(note)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
