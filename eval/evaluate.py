#!/usr/bin/env python3
"""Score method-produced latency artifacts against the benchmark reference."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict

from .metrics import degenerate_f1, latency_mae, normal_retention, pairwise_accuracy


ROOT = Path(__file__).resolve().parents[1]
BENCHMARK_MANIFEST = ROOT / "data" / "benchmark" / "benchmark_manifest.json"
ARTIFACTS_DIR = ROOT / "scoring" / "artifacts"
METHOD_OUTPUTS = ARTIFACTS_DIR / "method_outputs.json"
SHORTFORM_SLICES = {
    "full": None,
    "train": [
        "stream_fast",
        "stream_medium",
        "stream_slow",
        "stream_very_slow",
        "degenerate_prefix",
    ],
    "test": [
        "stream_medium",
        "stream_slow",
        "stream_very_slow",
        "degenerate_prefix",
        "degenerate_extreme",
    ],
}
SLICE_MIN_REFERENCE_GAP_MS = {
    "full": 0.0,
    "train": 238.0,
    "test": 350.0,
}


def _load_json(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(
            f"Missing {path}. Run `bash scripts/method.sh` or "
            "`python3 method/run_omnisteval.py` before evaluating."
        )
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def evaluate_shortform(manifest: dict, method_outputs: dict, min_reference_gap_ms: float = 0.0) -> dict:
    reference = {
        system_id: float(info["true_latency_ms"])
        for system_id, info in manifest["systems"].items()
    }
    expected_degenerate = {
        system_id: bool(info.get("is_degenerate", False))
        for system_id, info in manifest["systems"].items()
    }
    metric_values: Dict[str, Dict[str, float]] = {name: {} for name in ("yaal", "al", "laal", "ap", "dal")}
    predicted_degenerate: Dict[str, bool] = {}

    for system_id in reference:
        scores = method_outputs[system_id]
        for metric_name in metric_values:
            metric_values[metric_name][system_id] = float(scores[metric_name])
        predicted_degenerate[system_id] = scores["degenerate_policy"] == "YES"

    filtered_reference = {k: v for k, v in reference.items() if not predicted_degenerate.get(k, False)}
    filtered_values = {
        metric_name: {key: value for key, value in values.items() if key in filtered_reference}
        for metric_name, values in metric_values.items()
    }

    return {
        "shortform_pairwise_accuracy": {
            "results": {
                "yaal": {
                    "yaal_accuracy": round(pairwise_accuracy(metric_values["yaal"], reference, min_reference_gap_ms), 4),
                    "latency_mae_ms": round(latency_mae(metric_values["yaal"], reference), 4),
                    "degenerate_policy_f1": round(degenerate_f1(predicted_degenerate, expected_degenerate), 4),
                },
                "al": {
                    "al_accuracy": round(pairwise_accuracy(metric_values["al"], reference, min_reference_gap_ms), 4),
                    "latency_mae_ms": round(latency_mae(metric_values["al"], reference), 4),
                },
                "laal": {
                    "laal_accuracy": round(pairwise_accuracy(metric_values["laal"], reference, min_reference_gap_ms), 4),
                    "latency_mae_ms": round(latency_mae(metric_values["laal"], reference), 4),
                },
                "dal": {
                    "dal_accuracy": round(pairwise_accuracy(metric_values["dal"], reference, min_reference_gap_ms), 4),
                    "latency_mae_ms": round(latency_mae(metric_values["dal"], reference), 4),
                },
                "ap": {"ap_accuracy": round(pairwise_accuracy(metric_values["ap"], reference, min_reference_gap_ms), 4)},
            }
        },
        "shortform_filtered_accuracy": {
            "results": {
                "yaal": {
                    "yaal_accuracy": round(pairwise_accuracy(filtered_values["yaal"], filtered_reference, min_reference_gap_ms), 4),
                    "filtered_latency_mae_ms": round(latency_mae(filtered_values["yaal"], filtered_reference), 4),
                    "normal_policy_retention": round(normal_retention(predicted_degenerate, expected_degenerate), 4),
                },
                "al": {
                    "al_accuracy": round(pairwise_accuracy(filtered_values["al"], filtered_reference, min_reference_gap_ms), 4),
                    "filtered_latency_mae_ms": round(latency_mae(filtered_values["al"], filtered_reference), 4),
                },
                "laal": {
                    "laal_accuracy": round(pairwise_accuracy(filtered_values["laal"], filtered_reference, min_reference_gap_ms), 4),
                    "filtered_latency_mae_ms": round(latency_mae(filtered_values["laal"], filtered_reference), 4),
                },
                "dal": {
                    "dal_accuracy": round(pairwise_accuracy(filtered_values["dal"], filtered_reference, min_reference_gap_ms), 4),
                    "filtered_latency_mae_ms": round(latency_mae(filtered_values["dal"], filtered_reference), 4),
                },
                "ap": {"ap_accuracy": round(pairwise_accuracy(filtered_values["ap"], filtered_reference, min_reference_gap_ms), 4)},
            }
        },
    }


def restrict_shortform(manifest: dict, method_outputs: dict, slice_name: str) -> tuple[dict, dict]:
    """Return the requested visible/held-out subset without invoking method code."""
    system_ids = SHORTFORM_SLICES[slice_name]
    if system_ids is None:
        return manifest, method_outputs
    missing_manifest = [system_id for system_id in system_ids if system_id not in manifest["systems"]]
    missing_outputs = [system_id for system_id in system_ids if system_id not in method_outputs]
    if missing_manifest or missing_outputs:
        raise KeyError(
            f"Slice {slice_name} cannot be scored; missing manifest={missing_manifest}, "
            f"missing outputs={missing_outputs}"
        )
    sliced_manifest = {
        "references": manifest["references"],
        "systems": {system_id: manifest["systems"][system_id] for system_id in system_ids},
    }
    sliced_outputs = {system_id: method_outputs[system_id] for system_id in system_ids}
    return sliced_manifest, sliced_outputs


def evaluate_longform_context(manifest: dict, method_outputs: dict) -> dict:
    reference = {
        system_id: float(info["true_latency_ms"])
        for system_id, info in manifest["systems"].items()
    }
    metric_values: Dict[str, Dict[str, float]] = {
        name: {} for name in ("long_yaal", "long_al", "long_laal", "long_ap", "long_dal")
    }
    for system_id in reference:
        scores = method_outputs[system_id]
        for metric_name in metric_values:
            metric_values[metric_name][system_id] = float(scores[metric_name])

    return {
        "longform_pairwise_accuracy": {
            "results": {
                "long_yaal": {
                    "long_yaal_accuracy": round(pairwise_accuracy(metric_values["long_yaal"], reference), 4),
                    "long_latency_mae_ms": round(latency_mae(metric_values["long_yaal"], reference), 4),
                },
                "long_al": {
                    "long_al_accuracy": round(pairwise_accuracy(metric_values["long_al"], reference), 4),
                    "long_latency_mae_ms": round(latency_mae(metric_values["long_al"], reference), 4),
                },
                "long_laal": {
                    "long_laal_accuracy": round(pairwise_accuracy(metric_values["long_laal"], reference), 4),
                    "long_latency_mae_ms": round(latency_mae(metric_values["long_laal"], reference), 4),
                },
                "long_dal": {
                    "long_dal_accuracy": round(pairwise_accuracy(metric_values["long_dal"], reference), 4),
                    "long_latency_mae_ms": round(latency_mae(metric_values["long_dal"], reference), 4),
                },
                "long_ap": {"long_ap_accuracy": round(pairwise_accuracy(metric_values["long_ap"], reference), 4)},
            }
        }
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate latency metric artifacts.")
    parser.add_argument(
        "output_path",
        nargs="?",
        default=str(ROOT / "scoring" / "scores.json"),
        help="Path to the scores.json file to write.",
    )
    parser.add_argument(
        "--method-outputs",
        default=str(METHOD_OUTPUTS),
        help="JSON artifacts produced by method/run_omnisteval.py.",
    )
    parser.add_argument(
        "--slice",
        choices=sorted(SHORTFORM_SLICES),
        default="full",
        help="Short-form slice to score. Train/test slices read the same method artifacts.",
    )
    args = parser.parse_args()

    benchmark = _load_json(BENCHMARK_MANIFEST)
    method_outputs = _load_json(Path(args.method_outputs))

    shortform_manifest, shortform_outputs = restrict_shortform(
        benchmark["shortform"],
        method_outputs["shortform"],
        args.slice,
    )
    experiments = evaluate_shortform(
        shortform_manifest,
        shortform_outputs,
        min_reference_gap_ms=SLICE_MIN_REFERENCE_GAP_MS[args.slice],
    )
    longform_context = evaluate_longform_context(benchmark["longform"], method_outputs["longform"])
    payload = {"experiments": experiments}
    if args.slice != "full":
        payload["_meta"] = {
            "slice": args.slice,
            "split_role": "visible_train" if args.slice == "train" else "held_out_test",
            "benchmark": "omnisteval_latency",
            "min_reference_gap_ms": SLICE_MIN_REFERENCE_GAP_MS[args.slice],
        }

    output_path = Path(args.output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    (ARTIFACTS_DIR / "longform_context.json").write_text(
        json.dumps({"experiments": longform_context}, indent=2) + "\n",
        encoding="utf-8",
    )
    (ARTIFACTS_DIR / "official_examples.json").write_text(
        json.dumps(method_outputs.get("official_examples", {}), indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
