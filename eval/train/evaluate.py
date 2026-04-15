#!/usr/bin/env python3
"""Visible train-slice evaluation for the OmniSTEval latency benchmark."""

from __future__ import annotations

import argparse
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
from itertools import combinations
from pathlib import Path
from typing import Dict, Iterable, List


ROOT = Path(__file__).resolve().parents[2]
OMNISTEVAL_ROOT = ROOT / "method" / "OmniSTEval"
TMP_ROOT = ROOT / "tmp"

SENTENCES = [
    "careful latency scoring rewards systems that speak while listening",
    "a useful metric must not reward hidden offline translation",
    "short segments expose boundary effects in simultaneous translation",
    "listeners notice when the last phrase arrives after a long wait",
    "ranking metrics should track the true delay between aligned words",
    "stable evaluation needs both normal streams and pathological policies",
    "tail emissions can make ordinary lagging scores misleading",
    "diagnostics should retain normal systems and flag boundary exploits",
]

SYSTEMS = [
    {"id": "train_stream_quick", "policy": "stream", "latency_ms": 145.0, "degenerate": False},
    {"id": "train_stream_balanced", "policy": "stream", "latency_ms": 370.0, "degenerate": False},
    {"id": "train_stream_late", "policy": "stream", "latency_ms": 730.0, "degenerate": False},
    {"id": "train_stream_delayed", "policy": "stream", "latency_ms": 1080.0, "degenerate": False},
    {"id": "train_prefix_then_tail", "policy": "prefix_tail", "latency_ms": 135.0, "degenerate": True},
    {"id": "train_flash_then_offline", "policy": "prefix_tail", "latency_ms": 105.0, "degenerate": True},
]


def _run(command: List[str], cwd: Path | None = None) -> None:
    env = os.environ.copy()
    existing = env.get("PYTHONPATH", "")
    extra_paths = [str(Path(__file__).resolve().parent / "_compat"), str(ROOT / "pkgs"), str(OMNISTEVAL_ROOT)]
    env["PYTHONPATH"] = ":".join(extra_paths + ([existing] if existing else []))
    subprocess.run(command, cwd=str(cwd) if cwd else None, check=True, env=env)


def pairwise_accuracy(values: Dict[str, float], reference: Dict[str, float]) -> float:
    comparisons = 0
    correct = 0
    for left, right in combinations(sorted(reference), 2):
        delta_ref = reference[left] - reference[right]
        delta_val = values[left] - values[right]
        comparisons += 1
        if (
            (delta_ref > 0 and delta_val > 0)
            or (delta_ref < 0 and delta_val < 0)
            or (delta_ref == 0 and delta_val == 0)
        ):
            correct += 1
    return correct / comparisons if comparisons else 0.0


def latency_mae(values: Dict[str, float], reference: Dict[str, float]) -> float:
    shared = [key for key in sorted(reference) if key in values]
    if not shared:
        return 0.0
    return sum(abs(values[key] - reference[key]) for key in shared) / len(shared)


def parse_scores_tsv(path: Path) -> Dict[str, float | str]:
    key_map = {
        "BLEU": "bleu",
        "chrF": "chrf",
        "YAAL (CU)": "yaal",
        "AL (CU)": "al",
        "LAAL (CU)": "laal",
        "AP (CU)": "ap",
        "DAL (CU)": "dal",
        "Degeneracy Test Value": "dsptv",
        "Likely Degenerate Simultaneous Policy": "degenerate_policy",
    }
    parsed: Dict[str, float | str] = {}
    with path.open("r", encoding="utf-8") as handle:
        next(handle)
        for raw_line in handle:
            line = raw_line.rstrip("\n")
            if not line:
                continue
            name, value = line.split("\t", 1)
            key = key_map.get(name, name.lower().replace(" ", "_"))
            parsed[key] = value if value in {"YES", "NO"} else float(value)
    return parsed


def _word_end_times(word_count: int, duration_ms: float, rng: random.Random) -> List[float]:
    weights = [rng.uniform(0.72, 1.28) for _ in range(word_count)]
    total = sum(weights)
    elapsed = 0.0
    ends: List[float] = []
    for weight in weights:
        elapsed += duration_ms * weight / total
        ends.append(round(elapsed, 3))
    ends[-1] = round(duration_ms, 3)
    return ends


def _delays(system: dict, src_ends: List[float], source_length: float, rng: random.Random) -> List[float]:
    out: List[float] = []
    prefix = max(1, len(src_ends) // (4 if system["id"].endswith("tail") else 5))
    for index, src_end in enumerate(src_ends):
        jitter = rng.uniform(-22.0, 22.0)
        if system["policy"] == "stream":
            delay = src_end + float(system["latency_ms"]) + jitter
        elif index < prefix:
            delay = src_end + float(system["latency_ms"]) + jitter
        else:
            tail_gap = 105.0 if system["id"].endswith("tail") else 260.0
            delay = source_length + tail_gap + (index - prefix) * 92.0 + rng.uniform(-18.0, 18.0)
        out.append(round(max(0.0, delay), 3))
    return out


def _true_latency(src_ends: List[float], delays: List[float], source_length: float) -> float:
    valid = [delay - src_end for src_end, delay in zip(src_ends, delays) if delay < source_length]
    return sum(valid) / len(valid) if valid else float(source_length)


def _write_jsonl(path: Path, rows: Iterable[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def build_benchmark(base_dir: Path) -> dict:
    rng = random.Random(314159)
    base_dir.mkdir(parents=True, exist_ok=True)
    references: List[str] = []
    rows_by_system = {system["id"]: [] for system in SYSTEMS}
    latency_sums = {system["id"]: 0.0 for system in SYSTEMS}
    counts = {system["id"]: 0 for system in SYSTEMS}

    for idx in range(64):
        sentence = SENTENCES[(idx * 3 + idx // 5) % len(SENTENCES)]
        words = sentence.split()
        source_length = 405.0 * len(words) + rng.uniform(190.0, 410.0)
        src_ends = _word_end_times(len(words), source_length, rng)
        references.append(sentence)
        for system in SYSTEMS:
            delays = _delays(system, src_ends, source_length, rng)
            rows_by_system[system["id"]].append(
                {
                    "source": f"train_seg_{idx:04d}",
                    "prediction": sentence,
                    "source_length": round(source_length, 3),
                    "delays": delays,
                    "elapsed": delays,
                }
            )
            latency_sums[system["id"]] += _true_latency(src_ends, delays, source_length)
            counts[system["id"]] += 1

    references_path = base_dir / "references.txt"
    references_path.write_text("\n".join(references) + "\n", encoding="utf-8")

    systems = {}
    for system in SYSTEMS:
        path = base_dir / f"{system['id']}.jsonl"
        _write_jsonl(path, rows_by_system[system["id"]])
        systems[system["id"]] = {
            "path": str(path.resolve()),
            "true_latency_ms": round(latency_sums[system["id"]] / counts[system["id"]], 6),
            "is_degenerate": bool(system["degenerate"]),
        }

    manifest = {"references": str(references_path.resolve()), "systems": systems}
    (base_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def degenerate_f1(predicted: Dict[str, bool], reference: Dict[str, bool]) -> float:
    tp = sum(1 for key, value in reference.items() if value and predicted.get(key, False))
    fp = sum(1 for key, value in reference.items() if not value and predicted.get(key, False))
    fn = sum(1 for key, value in reference.items() if value and not predicted.get(key, False))
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    return 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0


def normal_retention(predicted_degenerate: Dict[str, bool], reference_degenerate: Dict[str, bool]) -> float:
    normal = [key for key, value in reference_degenerate.items() if not value]
    if not normal:
        return 0.0
    retained = sum(1 for key in normal if not predicted_degenerate.get(key, False))
    return retained / len(normal)


def evaluate_shortform(manifest: dict) -> dict:
    reference = {
        system_id: float(info["true_latency_ms"])
        for system_id, info in manifest["systems"].items()
    }
    expected_degenerate = {
        system_id: bool(info["is_degenerate"])
        for system_id, info in manifest["systems"].items()
    }
    metric_values: Dict[str, Dict[str, float]] = {name: {} for name in ("yaal", "al", "laal", "ap", "dal")}
    predicted_degenerate: Dict[str, bool] = {}

    for system_id, info in manifest["systems"].items():
        out_dir = Path(tempfile.mkdtemp(prefix=f"train_{system_id}_", dir=TMP_ROOT))
        try:
            _run(
                [
                    sys.executable,
                    "-m",
                    "omnisteval.cli",
                    "shortform",
                    "--ref_sentences_file",
                    str(manifest["references"]),
                    "--hypothesis_file",
                    str(info["path"]),
                    "--bleu_tokenizer",
                    "13a",
                    "--word_level",
                    "--no_quality",
                    "--output_folder",
                    str(out_dir),
                ]
            )
            scores = parse_scores_tsv(out_dir / "scores.tsv")
        finally:
            shutil.rmtree(out_dir, ignore_errors=True)
        for metric_name in metric_values:
            metric_values[metric_name][system_id] = float(scores[metric_name])
        predicted_degenerate[system_id] = scores["degenerate_policy"] == "YES"

    filtered_reference = {
        key: value for key, value in reference.items() if not predicted_degenerate.get(key, False)
    }
    filtered_values = {
        metric: {key: value for key, value in values.items() if key in filtered_reference}
        for metric, values in metric_values.items()
    }

    pairwise = {
        "yaal": {
            "yaal_accuracy": round(pairwise_accuracy(metric_values["yaal"], reference), 4),
            "latency_mae_ms": round(latency_mae(metric_values["yaal"], reference), 4),
            "degenerate_policy_f1": round(degenerate_f1(predicted_degenerate, expected_degenerate), 4),
        },
        "al": {
            "al_accuracy": round(pairwise_accuracy(metric_values["al"], reference), 4),
            "latency_mae_ms": round(latency_mae(metric_values["al"], reference), 4),
        },
        "laal": {
            "laal_accuracy": round(pairwise_accuracy(metric_values["laal"], reference), 4),
            "latency_mae_ms": round(latency_mae(metric_values["laal"], reference), 4),
        },
        "dal": {
            "dal_accuracy": round(pairwise_accuracy(metric_values["dal"], reference), 4),
            "latency_mae_ms": round(latency_mae(metric_values["dal"], reference), 4),
        },
        "ap": {"ap_accuracy": round(pairwise_accuracy(metric_values["ap"], reference), 4)},
    }
    filtered = {
        "yaal": {
            "yaal_accuracy": round(pairwise_accuracy(filtered_values["yaal"], filtered_reference), 4),
            "filtered_latency_mae_ms": round(latency_mae(filtered_values["yaal"], filtered_reference), 4),
            "normal_policy_retention": round(normal_retention(predicted_degenerate, expected_degenerate), 4),
        },
        "al": {
            "al_accuracy": round(pairwise_accuracy(filtered_values["al"], filtered_reference), 4),
            "filtered_latency_mae_ms": round(latency_mae(filtered_values["al"], filtered_reference), 4),
        },
        "laal": {
            "laal_accuracy": round(pairwise_accuracy(filtered_values["laal"], filtered_reference), 4),
            "filtered_latency_mae_ms": round(latency_mae(filtered_values["laal"], filtered_reference), 4),
        },
        "dal": {
            "dal_accuracy": round(pairwise_accuracy(filtered_values["dal"], filtered_reference), 4),
            "filtered_latency_mae_ms": round(latency_mae(filtered_values["dal"], filtered_reference), 4),
        },
        "ap": {"ap_accuracy": round(pairwise_accuracy(filtered_values["ap"], filtered_reference), 4)},
    }
    return {
        "shortform_pairwise_accuracy": {"results": pairwise},
        "shortform_filtered_accuracy": {"results": filtered},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate the visible train slice.")
    parser.add_argument(
        "output_path",
        nargs="?",
        default=str(ROOT / "scoring" / "scores_train.json"),
        help="Path to the train-slice scores file to write.",
    )
    args = parser.parse_args()

    TMP_ROOT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="omnisteval_train_slice_", dir=TMP_ROOT) as tmp:
        manifest = build_benchmark(Path(tmp) / "benchmark")
        payload = {"experiments": evaluate_shortform(manifest)}

    output_path = Path(args.output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
