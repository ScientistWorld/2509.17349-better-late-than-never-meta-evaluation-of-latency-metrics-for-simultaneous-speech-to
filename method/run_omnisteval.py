#!/usr/bin/env python3
"""Run the paper method through the vendored OmniSTEval CLI.

This script writes method artifacts consumed by eval/evaluate.py. Evaluation
code intentionally does not import or invoke this module, so future methods can
replace these artifacts while keeping the same scorer.
"""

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


ROOT = Path(__file__).resolve().parents[1]
BENCHMARK_DIR = ROOT / "data" / "benchmark"
ARTIFACTS_DIR = ROOT / "scoring" / "artifacts"
OFFICIAL_EXAMPLES_DIR = ROOT / "method" / "OmniSTEval" / "examples"
OMNISTEVAL_ROOT = ROOT / "method" / "OmniSTEval"


def _run(command: list[str]) -> None:
    env = os.environ.copy()
    existing = env.get("PYTHONPATH", "")
    extra_paths = [str(ROOT / "pkgs"), str(OMNISTEVAL_ROOT)]
    env["PYTHONPATH"] = ":".join(extra_paths + ([existing] if existing else []))
    subprocess.run(command, check=True, env=env)


def parse_scores_tsv(path: Path) -> Dict[str, float | str]:
    key_map = {
        "YAAL (CU)": "yaal",
        "AL (CU)": "al",
        "LAAL (CU)": "laal",
        "AP (CU)": "ap",
        "DAL (CU)": "dal",
        "LongYAAL (CU)": "long_yaal",
        "LongAL (CU)": "long_al",
        "LongLAAL (CU)": "long_laal",
        "LongAP (CU)": "long_ap",
        "LongDAL (CU)": "long_dal",
        "Simultaneous Words Fraction (%)": "swf",
        "Expected Simul. Words Fraction (%)": "efsw",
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


def build_benchmark() -> dict:
    _run([sys.executable, str(ROOT / "data" / "generate_benchmark.py"), str(BENCHMARK_DIR)])
    with (BENCHMARK_DIR / "benchmark_manifest.json").open("r", encoding="utf-8") as handle:
        return json.load(handle)


def run_shortform(manifest: dict) -> dict:
    outputs: Dict[str, Dict[str, float | str]] = {}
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
            outputs[system_id] = parse_scores_tsv(out_dir / "scores.tsv")
        finally:
            shutil.rmtree(out_dir, ignore_errors=True)
    return outputs


def run_longform(manifest: dict) -> dict:
    outputs: Dict[str, Dict[str, float | str]] = {}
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
            outputs[system_id] = parse_scores_tsv(out_dir / "scores.tsv")
        finally:
            shutil.rmtree(out_dir, ignore_errors=True)
    return outputs


def run_official_examples() -> Dict[str, Dict[str, float | str]]:
    outputs: Dict[str, Dict[str, float | str]] = {}
    examples = {
        "official_shortform_degenerate": [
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
        ],
        "official_longform_resegmentation": [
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
        ],
    }
    for name, command in examples.items():
        out_dir = Path(tempfile.mkdtemp(prefix=f"{name}_", dir=ROOT / "tmp"))
        try:
            _run(command + ["--output_folder", str(out_dir)])
            outputs[name] = parse_scores_tsv(out_dir / "scores.tsv")
        finally:
            shutil.rmtree(out_dir, ignore_errors=True)
    return outputs


def main() -> None:
    parser = argparse.ArgumentParser(description="Run OmniSTEval and write method artifacts.")
    parser.add_argument(
        "--output",
        default=str(ARTIFACTS_DIR / "method_outputs.json"),
        help="Artifact path consumed by scripts/evaluate.sh.",
    )
    args = parser.parse_args()

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    (ROOT / "tmp").mkdir(parents=True, exist_ok=True)
    benchmark = build_benchmark()
    payload = {
        "shortform": run_shortform(benchmark["shortform"]),
        "longform": run_longform(benchmark["longform"]),
        "official_examples": run_official_examples(),
    }
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
