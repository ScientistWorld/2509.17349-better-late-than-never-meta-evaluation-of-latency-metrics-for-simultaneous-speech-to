#!/usr/bin/env python3
"""Run the workspace evaluation using the vendored OmniSTEval CLI."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict

from .metrics import pairwise_accuracy, parse_scores_tsv


ROOT = Path(__file__).resolve().parents[1]
BENCHMARK_DIR = ROOT / "data" / "benchmark"
ARTIFACTS_DIR = ROOT / "scoring" / "artifacts"
OFFICIAL_EXAMPLES_DIR = ROOT / "method" / "OmniSTEval" / "examples"
OMNISTEVAL_ROOT = ROOT / "method" / "OmniSTEval"


def _run(command: list[str], cwd: Path | None = None) -> None:
    env = os.environ.copy()
    existing = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = str(OMNISTEVAL_ROOT) if not existing else f"{OMNISTEVAL_ROOT}:{existing}"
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
    for name, (command, scores_path) in targets.items():
        _run(command)
        outputs[name] = parse_scores_tsv(str(scores_path))
    return outputs


def evaluate_shortform(manifest: dict) -> dict:
    results_dir = ARTIFACTS_DIR / "synthetic_shortform"
    shutil.rmtree(results_dir, ignore_errors=True)
    results_dir.mkdir(parents=True, exist_ok=True)

    reference = {
        system_id: float(info["true_latency_ms"])
        for system_id, info in manifest["systems"].items()
    }
    metric_values: Dict[str, Dict[str, float]] = {name: {} for name in ("yaal", "al", "laal", "ap", "dal")}
    degeneracy: Dict[str, str] = {}

    for system_id, info in manifest["systems"].items():
        out_dir = results_dir / system_id
        _run(
            [
                sys.executable,
                "-m",
                "omnisteval.cli",
                "shortform",
                "--ref_sentences_file",
                str(BENCHMARK_DIR / "shortform" / "references.txt"),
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
        for metric_name in metric_values:
            metric_values[metric_name][system_id] = float(scores[metric_name])
        degeneracy[system_id] = str(scores["degenerate_policy"])

    filtered_reference = {k: v for k, v in reference.items() if degeneracy[k] != "YES"}

    return {
        "shortform_pairwise_accuracy": {
            "results": {
                "yaal": {"yaal_accuracy": round(pairwise_accuracy(metric_values["yaal"], reference), 4)},
                "al": {"al_accuracy": round(pairwise_accuracy(metric_values["al"], reference), 4)},
                "laal": {"laal_accuracy": round(pairwise_accuracy(metric_values["laal"], reference), 4)},
                "dal": {"dal_accuracy": round(pairwise_accuracy(metric_values["dal"], reference), 4)},
                "ap": {"ap_accuracy": round(pairwise_accuracy(metric_values["ap"], reference), 4)}
            }
        },
        "shortform_filtered_accuracy": {
            "results": {
                "yaal": {
                    "yaal_accuracy": round(
                        pairwise_accuracy(
                            {k: v for k, v in metric_values["yaal"].items() if k in filtered_reference},
                            filtered_reference,
                        ),
                        4,
                    )
                },
                "al": {
                    "al_accuracy": round(
                        pairwise_accuracy(
                            {k: v for k, v in metric_values["al"].items() if k in filtered_reference},
                            filtered_reference,
                        ),
                        4,
                    )
                },
                "laal": {
                    "laal_accuracy": round(
                        pairwise_accuracy(
                            {k: v for k, v in metric_values["laal"].items() if k in filtered_reference},
                            filtered_reference,
                        ),
                        4,
                    )
                },
                "dal": {
                    "dal_accuracy": round(
                        pairwise_accuracy(
                            {k: v for k, v in metric_values["dal"].items() if k in filtered_reference},
                            filtered_reference,
                        ),
                        4,
                    )
                },
                "ap": {
                    "ap_accuracy": round(
                        pairwise_accuracy(
                            {k: v for k, v in metric_values["ap"].items() if k in filtered_reference},
                            filtered_reference,
                        ),
                        4,
                    )
                }
            }
        }
    }


def evaluate_longform(manifest: dict) -> dict:
    results_dir = ARTIFACTS_DIR / "synthetic_longform"
    shutil.rmtree(results_dir, ignore_errors=True)
    results_dir.mkdir(parents=True, exist_ok=True)

    reference = {
        system_id: float(info["true_latency_ms"])
        for system_id, info in manifest["systems"].items()
    }
    metric_values: Dict[str, Dict[str, float]] = {name: {} for name in ("long_yaal", "long_al", "long_laal", "long_ap", "long_dal")}

    for system_id, info in manifest["systems"].items():
        out_dir = results_dir / system_id
        _run(
            [
                sys.executable,
                "-m",
                "omnisteval.cli",
                "longform",
                "--speech_segmentation",
                str(BENCHMARK_DIR / "longform" / "segmentation.yaml"),
                "--ref_sentences_file",
                str(BENCHMARK_DIR / "longform" / "references.txt"),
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
        for metric_name in metric_values:
            metric_values[metric_name][system_id] = float(scores[metric_name])

    return {
        "longform_pairwise_accuracy": {
            "results": {
                "long_yaal": {"long_yaal_accuracy": round(pairwise_accuracy(metric_values["long_yaal"], reference), 4)},
                "long_al": {"long_al_accuracy": round(pairwise_accuracy(metric_values["long_al"], reference), 4)},
                "long_laal": {"long_laal_accuracy": round(pairwise_accuracy(metric_values["long_laal"], reference), 4)},
                "long_dal": {"long_dal_accuracy": round(pairwise_accuracy(metric_values["long_dal"], reference), 4)},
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
    experiments["_official_examples"] = {
        "results": {
            name: {
                key: value
                for key, value in metrics.items()
                if isinstance(value, float)
            }
            for name, metrics in official.items()
        }
    }

    payload = {"experiments": experiments}
    output_path = Path(args.output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
