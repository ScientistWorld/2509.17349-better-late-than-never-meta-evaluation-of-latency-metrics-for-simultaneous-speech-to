#!/usr/bin/env python3
"""Run the workspace evaluation using the vendored OmniSTEval CLI."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict

from .metrics import degenerate_f1, latency_mae, normal_retention, pairwise_accuracy, parse_scores_tsv


ROOT = Path(__file__).resolve().parents[1]
# data/ is read-only in the sciworld workspace; stage the generated
# benchmark in a writable location under the workspace root.
BENCHMARK_DIR = ROOT / "shared" / "benchmark"
ARTIFACTS_DIR = ROOT / "scoring" / "artifacts"
OFFICIAL_EXAMPLES_DIR = ROOT / "method" / "OmniSTEval" / "examples"
OMNISTEVAL_ROOT = ROOT / "method" / "OmniSTEval"


def _run(command: list[str], cwd: Path | None = None) -> None:
    env = os.environ.copy()
    existing = env.get("PYTHONPATH", "")
    extra_paths = [str(ROOT / "pkgs"), str(OMNISTEVAL_ROOT)]
    env["PYTHONPATH"] = ":".join(extra_paths + ([existing] if existing else []))
    subprocess.run(command, cwd=str(cwd) if cwd else None, check=True, env=env)


def ensure_omnisteval_runnable() -> None:
    try:
        _run([sys.executable, "-m", "omnisteval.cli", "--help"])
    except Exception as exc:  # pragma: no cover
        raise RuntimeError(
            "Could not run omnisteval.cli from the vendored source tree."
        ) from exc


def build_benchmark() -> dict:
    _run([sys.executable, str(ROOT / "data" / "generate_benchmark.py"), str(BENCHMARK_DIR)])
    with (BENCHMARK_DIR / "benchmark_manifest.json").open("r", encoding="utf-8") as handle:
        return json.load(handle)


def run_official_examples() -> Dict[str, Dict[str, float | str]]:
    outputs: Dict[str, Dict[str, float | str]] = {}
    targets = {
        "official_shortform_degenerate": (
            [
                sys.executable,
                "-m",
                "omnisteval.cli",
                "shortform",
                "--ref_sentences_file",
                str(OFFICIAL_EXAMPLES_DIR / "short_form_degenerate_policy_example" / "references.txt"),
                "--hypothesis_file",
                str(OFFICIAL_EXAMPLES_DIR / "short_form_degenerate_policy_example" / "instances.log"),
                "--bleu_tokenizer",
                "13a",
                "--word_level",
                "--output_folder",
                str(ARTIFACTS_DIR / "official_shortform_degenerate"),
            ],
            ARTIFACTS_DIR / "official_shortform_degenerate" / "scores.tsv",
        ),
        "official_longform_resegmentation": (
            [
                sys.executable,
                "-m",
                "omnisteval.cli",
                "longform",
                "--speech_segmentation",
                str(OFFICIAL_EXAMPLES_DIR / "speech_resegmentation_example" / "ref_segments.yaml"),
                "--ref_sentences_file",
                str(OFFICIAL_EXAMPLES_DIR / "speech_resegmentation_example" / "references.txt"),
                "--hypothesis_file",
                str(OFFICIAL_EXAMPLES_DIR / "speech_resegmentation_example" / "instances.log"),
                "--hypothesis_format",
                "jsonl",
                "--bleu_tokenizer",
                "13a",
                "--word_level",
                "--fix_simuleval_emission_ca",
                "--output_folder",
                str(ARTIFACTS_DIR / "official_longform_resegmentation"),
            ],
            ARTIFACTS_DIR / "official_longform_resegmentation" / "scores.tsv",
        ),
    }
    for name, (command, _scores_path) in targets.items():
        out_dir = Path(tempfile.mkdtemp(prefix=f"{name}_", dir=ROOT / "tmp"))
        try:
            patched_command = command[:-1] + [str(out_dir)]
            _run(patched_command)
            outputs[name] = parse_scores_tsv(str(out_dir / "scores.tsv"))
        finally:
            shutil.rmtree(out_dir, ignore_errors=True)
    return outputs


def evaluate_shortform(manifest: dict) -> dict:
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

    for system_id, info in manifest["systems"].items():
        out_dir = Path(tempfile.mkdtemp(prefix=f"shortform_{system_id}_", dir=ROOT / "tmp"))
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
            scores = parse_scores_tsv(str(out_dir / "scores.tsv"))
        finally:
            shutil.rmtree(out_dir, ignore_errors=True)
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
                "ap": {"ap_accuracy": round(pairwise_accuracy(metric_values["ap"], reference), 4)}
            }
        },
        "shortform_filtered_accuracy": {
            "results": {
                "yaal": {
                    "yaal_accuracy": round(
                        pairwise_accuracy(filtered_values["yaal"], filtered_reference),
                        4,
                    ),
                    "filtered_latency_mae_ms": round(latency_mae(filtered_values["yaal"], filtered_reference), 4),
                    "normal_policy_retention": round(normal_retention(predicted_degenerate, expected_degenerate), 4),
                },
                "al": {
                    "al_accuracy": round(
                        pairwise_accuracy(filtered_values["al"], filtered_reference),
                        4,
                    ),
                    "filtered_latency_mae_ms": round(latency_mae(filtered_values["al"], filtered_reference), 4),
                },
                "laal": {
                    "laal_accuracy": round(
                        pairwise_accuracy(filtered_values["laal"], filtered_reference),
                        4,
                    ),
                    "filtered_latency_mae_ms": round(latency_mae(filtered_values["laal"], filtered_reference), 4),
                },
                "dal": {
                    "dal_accuracy": round(
                        pairwise_accuracy(filtered_values["dal"], filtered_reference),
                        4,
                    ),
                    "filtered_latency_mae_ms": round(latency_mae(filtered_values["dal"], filtered_reference), 4),
                },
                "ap": {
                    "ap_accuracy": round(
                        pairwise_accuracy(filtered_values["ap"], filtered_reference),
                        4,
                    )
                }
            }
        }
    }


def evaluate_longform(manifest: dict) -> dict:
    reference = {
        system_id: float(info["true_latency_ms"])
        for system_id, info in manifest["systems"].items()
    }
    metric_values: Dict[str, Dict[str, float]] = {name: {} for name in ("long_yaal", "long_al", "long_laal", "long_ap", "long_dal")}

    for system_id, info in manifest["systems"].items():
        out_dir = Path(tempfile.mkdtemp(prefix=f"longform_{system_id}_", dir=ROOT / "tmp"))
        try:
            _run(
                [
                    sys.executable,
                    "-m",
                    "omnisteval.cli",
                    "longform",
                    "--speech_segmentation",
                    str(manifest["segmentation"]),
                    "--ref_sentences_file",
                    str(manifest["references"]),
                    "--hypothesis_file",
                    str(info["path"]),
                    "--hypothesis_format",
                    "jsonl",
                    "--bleu_tokenizer",
                    "13a",
                    "--word_level",
                    "--no_quality",
                    "--output_folder",
                    str(out_dir),
                ]
            )
            scores = parse_scores_tsv(str(out_dir / "scores.tsv"))
        finally:
            shutil.rmtree(out_dir, ignore_errors=True)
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
                "long_ap": {"long_ap_accuracy": round(pairwise_accuracy(metric_values["long_ap"], reference), 4)}
            }
        }
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate the OmniSTEval reproduction.")
    parser.add_argument(
        "output_path",
        nargs="?",
        default=str(ROOT / "scoring" / "scores.json"),
        help="Path to the scores.json file to write.",
    )
    args = parser.parse_args()

    ensure_omnisteval_runnable()
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    benchmark = build_benchmark()
    official = run_official_examples()

    experiments = {}
    experiments.update(evaluate_shortform(benchmark["shortform"]))
    experiments.update(evaluate_longform(benchmark["longform"]))

    payload = {"experiments": experiments}
    output_path = Path(args.output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (ARTIFACTS_DIR / "longform_context.json").write_text(
        json.dumps({"experiments": {"longform_pairwise_accuracy": experiments["longform_pairwise_accuracy"]}}, indent=2) + "\n",
        encoding="utf-8",
    )
    (ARTIFACTS_DIR / "official_examples.json").write_text(
        json.dumps(official, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
