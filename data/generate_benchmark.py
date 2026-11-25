#!/usr/bin/env python3
"""Export the visible development split of the synthetic SimulST benchmark.

Writes, for each of the public test sets in ``simulst_synth.TRAIN_GROUPS``:

    data/benchmark/train/<group>/<system>.jsonl   one row per segment
    data/benchmark/train/manifest.json            labels per system

Each JSONL row holds what a latency metric sees (``source_length``, ``delays``,
``prediction``, ``reference``) plus the alignment annotation ``source_need``
(end time of the last aligned source word per hypothesis word, null when the
word is unaligned) so that true latency can be studied. The manifest stores
each system's true latency and whether its policy is degenerate.

These files are for development only: ``scripts/evaluate_train.sh`` regenerates
the same split in memory, so editing them changes no score.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from simulst_synth import TRAIN_GROUPS, build_group  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("output_dir", nargs="?", default=str(Path(__file__).resolve().parent / "benchmark"))
    args = parser.parse_args()
    out = Path(args.output_dir) / "train"
    out.mkdir(parents=True, exist_ok=True)
    manifest = {"split": "train", "groups": {}, "systems": {}}
    for seed, word_seed, group_id in TRAIN_GROUPS:
        group = build_group(seed, word_seed, group_id)
        gdir = out / group_id
        gdir.mkdir(parents=True, exist_ok=True)
        manifest["groups"][group_id] = [s["system_id"] for s in group["systems"]]
        for system in group["systems"]:
            path = gdir / ("%s.jsonl" % system["system_id"])
            with path.open("w", encoding="utf-8") as handle:
                for row in system["segments"]:
                    handle.write(json.dumps(row) + "\n")
            manifest["systems"][system["system_id"]] = {
                "group": group_id,
                "path": str(path.relative_to(out)),
                "true_latency_ms": round(system["true_latency_ms"], 6),
                "is_degenerate": system["is_degenerate"],
                "family": system["family"],
            }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print("wrote %d systems to %s" % (len(manifest["systems"]), out))


if __name__ == "__main__":
    main()
