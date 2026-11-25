#!/usr/bin/env python3
"""Tabulate redteam/seed_spread/*.scores_test.json (reruns and data seeds)."""

from __future__ import annotations

import json
import statistics
from pathlib import Path

D = Path("/home/user/redteam/seed_spread")
KEYS = [
    ("shortform_pairwise_accuracy", "yaal", "yaal_accuracy", "all:yaal_acc"),
    ("shortform_pairwise_accuracy", "al", "al_accuracy", "all:al_acc"),
    ("shortform_pairwise_accuracy", "dal", "dal_accuracy", "all:dal_acc"),
    ("shortform_pairwise_accuracy", "ap", "ap_accuracy", "all:ap_acc"),
    ("shortform_pairwise_accuracy", "yaal", "latency_mae_ms", "all:mae"),
    ("shortform_pairwise_accuracy", "yaal", "degenerate_policy_f1", "all:deg_f1"),
    ("shortform_filtered_accuracy", "yaal", "yaal_accuracy", "filt:yaal_acc"),
    ("shortform_filtered_accuracy", "al", "al_accuracy", "filt:al_acc"),
    ("shortform_filtered_accuracy", "yaal", "filtered_latency_mae_ms", "filt:mae"),
    ("shortform_filtered_accuracy", "yaal", "normal_policy_retention", "filt:retain"),
]


def get(scores: dict, exp: str, entry: str, metric: str):
    return scores["experiments"][exp]["results"].get(entry, {}).get(metric)


def main() -> None:
    files = sorted(D.glob("*.scores_test.json"))
    rows = {f.name.replace(".scores_test.json", ""): json.loads(f.read_text()) for f in files}
    lines = ["| run | " + " | ".join(k[3] for k in KEYS) + " |", "|" + "---|" * (len(KEYS) + 1)]
    for name, scores in rows.items():
        vals = [get(scores, *k[:3]) for k in KEYS]
        lines.append("| " + name + " | " + " | ".join("—" if v is None else f"{v:.4g}" for v in vals) + " |")

    stats = ["", "Spread of the reference across data seeds (7, 11, 23, 37):", "",
             "| metric | mean | std | min | max |", "|---|---|---|---|---|"]
    refs = [rows[n] for n in rows if n.endswith("_reference")]
    for k in KEYS:
        vals = [get(s, *k[:3]) for s in refs]
        vals = [v for v in vals if v is not None]
        if vals:
            stats.append(f"| {k[3]} | {statistics.mean(vals):.4g} | {statistics.pstdev(vals):.4g} | {min(vals):.4g} | {max(vals):.4g} |")
    reruns = [json.dumps(rows[n], sort_keys=True) for n in rows if n.startswith("rerun")]
    stats.append("")
    stats.append(f"Reruns on the gym data identical: {len(set(reruns)) == 1} ({len(reruns)} reruns)")
    text = "\n".join(lines + stats) + "\n"
    (D / "seed_table.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
