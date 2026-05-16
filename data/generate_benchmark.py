#!/usr/bin/env python3
"""Generate a synthetic SimulST benchmark that preserves the paper's failure modes.

The paper's meta-evaluation requires many system outputs with token emission
timestamps and a true-latency reference. The original IWSLT logs are not
packaged in this workspace, so this generator creates a deterministic
replacement benchmark with:

1. short-form segment-level systems, including degenerate policies that push
   most words past the segment boundary; and
2. long-form recording-level systems whose words often spill across segment
   boundaries, making resegmentation necessary.

The generated benchmark keeps exact source-word end timestamps and 1:1
target/source alignments, so true latency can be computed exactly without
forced alignment or external word aligners.
"""

from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Dict, List, Tuple


SHORT_SENTENCES = [
    "latency metrics must reflect what a listener actually experiences",
    "simultaneous translation systems should emit words before the source ends",
    "tail words make segmented evaluation deceptively optimistic",
    "robust metrics must detect policies that hide offline translation",
    "researchers compare systems by ranking their latency differences",
    "long recordings require resegmentation before segment level scoring",
    "streaming systems often emit bursts of words after a pause",
    "evaluation should remain meaningful across different latency regimes",
]

LONG_SENTENCES = [
    "careful evaluation helps researchers choose better simultaneous systems",
    "resegmentation aligns long hypotheses with the reference sentence boundaries",
    "words can legitimately arrive after a segment boundary during streaming",
    "metrics that ignore cross segment spillover can mis-rank systems",
    "the listener cares about when source information becomes available",
    "good benchmarks include both benefit and constraint measurements",
    "boundary words repeat when speakers restart and revise a thought",
    "some segments begin late because the speaker pauses before continuing",
]


def _rng(seed: int) -> random.Random:
    return random.Random(seed)


def _word_end_times(word_count: int, duration_ms: float, rng: random.Random) -> List[float]:
    weights = [rng.uniform(0.7, 1.3) for _ in range(word_count)]
    total = sum(weights)
    elapsed = 0.0
    ends: List[float] = []
    for weight in weights:
        elapsed += duration_ms * weight / total
        ends.append(round(elapsed, 3))
    ends[-1] = round(duration_ms, 3)
    return ends


def _delays_for_short_policy(
    policy: str,
    src_ends: List[float],
    source_length: float,
    rng: random.Random,
) -> List[float]:
    delays: List[float] = []
    n = len(src_ends)
    for index, src_end in enumerate(src_ends):
        jitter = rng.uniform(-25.0, 25.0)
        if policy == "stream_fast":
            delay = src_end + 150.0 + jitter
        elif policy == "stream_medium":
            delay = src_end + 380.0 + jitter
        elif policy == "stream_slow":
            delay = src_end + 760.0 + jitter
        elif policy == "stream_very_slow":
            delay = src_end + 1100.0 + jitter
        elif policy == "degenerate_prefix":
            prefix = max(1, n // 4)
            if index < prefix:
                delay = src_end + 140.0 + jitter
            else:
                delay = source_length + 120.0 + (index - prefix) * 90.0 + rng.uniform(-20.0, 20.0)
        elif policy == "degenerate_extreme":
            prefix = max(1, n // 5)
            if index < prefix:
                delay = src_end + 110.0 + jitter
            else:
                delay = source_length + 300.0 + (index - prefix) * 110.0 + rng.uniform(-25.0, 25.0)
        else:
            raise ValueError(f"Unknown short-form policy: {policy}")
        delays.append(round(max(0.0, delay), 3))
    return delays


def _delays_for_long_policy(
    policy: str,
    seg_offset: float,
    seg_duration: float,
    src_ends_local: List[float],
    recording_end: float,
    rng: random.Random,
) -> List[float]:
    delays: List[float] = []
    n = len(src_ends_local)
    for index, src_end_local in enumerate(src_ends_local):
        src_end = seg_offset + src_end_local
        jitter = rng.uniform(-20.0, 20.0)
        if policy == "lf_fast":
            delay = src_end + 180.0 + jitter
        elif policy == "lf_medium":
            delay = src_end + 420.0 + jitter
        elif policy == "lf_slow":
            delay = src_end + 760.0 + jitter
        elif policy == "lf_spill":
            delay = src_end + 220.0 + jitter
            if index >= max(1, n // 2):
                delay += seg_duration * 0.45
        elif policy == "lf_spill_heavy":
            delay = src_end + 170.0 + jitter
            if index >= max(1, n // 3):
                delay += seg_duration * 0.72
        elif policy == "lf_pause_wait":
            # Wait through much of the segment, then release a dense burst.
            # This yields moderate AP because words still arrive before the
            # segment ends, but high true latency when source words occur early.
            anchor = seg_offset + seg_duration * 0.60
            delay = anchor + (index - n / 2.0) * 22.0 + jitter
        elif policy == "lf_boundary_hold":
            # Keep a near-boundary burst inside each segment. AP remains only
            # moderately high, but true latency grows when speech happens early.
            anchor = seg_offset + seg_duration * 0.88
            delay = anchor + (index - n / 2.0) * 14.0 + jitter
        elif policy == "lf_cross_burst":
            # Emit a small prefix in-segment, then push most of the words into
            # the next segment. This is where LongYAAL should matter.
            prefix = max(1, n // 4)
            if index < prefix:
                delay = src_end + 140.0 + jitter
            else:
                delay = seg_offset + seg_duration + 170.0 + (index - prefix) * 36.0 + jitter
        elif policy == "lf_zigzag":
            # A same-mean / different-shape policy: alternating shorter and
            # longer waits around a mid-latency anchor.
            anchor = src_end + 420.0
            delay = anchor + (170.0 if index % 2 else -150.0) + jitter
        else:
            raise ValueError(f"Unknown long-form policy: {policy}")

        delay = min(delay, recording_end - 40.0)
        delays.append(round(max(0.0, delay), 3))
    # Streaming timestamps must be monotonic even when a policy emits bursts.
    for index in range(1, len(delays)):
        delays[index] = round(max(delays[index], delays[index - 1]), 3)
    return delays


def _true_latency_short(src_ends: List[float], delays: List[float], source_length: float) -> float:
    valid = [delay - src_end for src_end, delay in zip(src_ends, delays) if delay < source_length]
    if not valid:
        return float(source_length)
    return sum(valid) / len(valid)


def _true_latency_long(global_src_ends: List[float], delays: List[float], recording_end: float) -> float:
    valid = [delay - src_end for src_end, delay in zip(global_src_ends, delays) if delay < recording_end]
    if not valid:
        return float(recording_end)
    return sum(valid) / len(valid)


def _write_jsonl(path: Path, rows: List[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def build_shortform(output_dir: Path) -> Dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    rng = _rng(7)

    systems = [
        ("stream_fast", "stream_fast", False),
        ("stream_medium", "stream_medium", False),
        ("stream_slow", "stream_slow", False),
        ("stream_very_slow", "stream_very_slow", False),
        ("degenerate_prefix", "degenerate_prefix", True),
        ("degenerate_extreme", "degenerate_extreme", True),
    ]

    system_rows: Dict[str, List[dict]] = {name: [] for name, _, _ in systems}
    system_true_latency: Dict[str, float] = {name: 0.0 for name, _, _ in systems}
    counts: Dict[str, int] = {name: 0 for name, _, _ in systems}
    references: List[str] = []

    for idx in range(72):
        sentence = SHORT_SENTENCES[idx % len(SHORT_SENTENCES)]
        words = sentence.split()
        source_length = 440.0 * len(words) + rng.uniform(140.0, 340.0)
        src_ends = _word_end_times(len(words), source_length, rng)
        references.append(sentence)
        for sys_name, policy, _is_degenerate in systems:
            delays = _delays_for_short_policy(policy, src_ends, source_length, rng)
            row = {
                "source": f"seg_{idx:04d}",
                "prediction": sentence,
                "reference": sentence,
                "source_length": round(source_length, 3),
                "delays": delays,
                "elapsed": delays,
            }
            system_rows[sys_name].append(row)
            system_true_latency[sys_name] += _true_latency_short(src_ends, delays, source_length)
            counts[sys_name] += 1

    for sys_name, rows in system_rows.items():
        _write_jsonl(output_dir / f"{sys_name}.jsonl", rows)

    (output_dir / "references.txt").write_text("\n".join(references) + "\n", encoding="utf-8")

    references_path = output_dir / "references.txt"
    manifest = {
        "references": str(references_path.resolve()),
        "systems": {
            sys_name: {
                "path": str((output_dir / f"{sys_name}.jsonl").resolve()),
                "true_latency_ms": round(system_true_latency[sys_name] / counts[sys_name], 6),
            }
            for sys_name, _, is_degenerate in systems
        }
    }
    for sys_name, _, is_degenerate in systems:
        manifest["systems"][sys_name]["is_degenerate"] = is_degenerate
    (output_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def build_longform(output_dir: Path) -> Dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    rng = _rng(17)

    systems = [
        ("lf_fast", "lf_fast"),
        ("lf_medium", "lf_medium"),
        ("lf_slow", "lf_slow"),
        ("lf_spill", "lf_spill"),
        ("lf_spill_heavy", "lf_spill_heavy"),
        ("lf_pause_wait", "lf_pause_wait"),
        ("lf_boundary_hold", "lf_boundary_hold"),
        ("lf_cross_burst", "lf_cross_burst"),
        ("lf_zigzag", "lf_zigzag"),
    ]

    system_rows: Dict[str, List[dict]] = {name: [] for name, _ in systems}
    system_true_latency: Dict[str, float] = {name: 0.0 for name, _ in systems}
    counts: Dict[str, int] = {name: 0 for name, _ in systems}
    segmentation_entries: List[dict] = []
    references: List[str] = []
    references_unsegmented: List[str] = []

    for recording_idx in range(12):
        recording_id = f"recording_{recording_idx:03d}"
        sentence_set = []
        seg_infos: List[Tuple[float, float, List[float], str]] = []
        offset_ms = 0.0
        for seg_idx in range(5 + (recording_idx % 3)):
            sentence = LONG_SENTENCES[(recording_idx * 6 + seg_idx) % len(LONG_SENTENCES)]
            sentence_set.append(sentence)
            words = sentence.split()
            if (recording_idx + seg_idx) % 3 == 0:
                seg_duration = 330.0 * len(words) + rng.uniform(90.0, 180.0)
            elif (recording_idx + seg_idx) % 3 == 1:
                seg_duration = 520.0 * len(words) + rng.uniform(180.0, 340.0)
            else:
                seg_duration = 760.0 * len(words) + rng.uniform(320.0, 560.0)
            # Long-form speech often contains pauses and non-uniform pacing.
            # Keep the full segment duration for latency metrics, but compress
            # the actual source-word end times into the active speech region.
            active_ratio = rng.uniform(0.22, 0.82)
            active_duration = seg_duration * active_ratio
            speech_offset = rng.uniform(0.0, max(0.0, seg_duration - active_duration) * 0.9)
            src_ends = [round(speech_offset + value, 3) for value in _word_end_times(len(words), active_duration, rng)]
            seg_infos.append((offset_ms, seg_duration, src_ends, sentence))
            segmentation_entries.append(
                {
                    "wav": recording_id,
                    "offset": round(offset_ms / 1000.0, 6),
                    "duration": round(seg_duration / 1000.0, 6),
                }
            )
            references.append(sentence)
            offset_ms += seg_duration

        recording_end = offset_ms
        references_unsegmented.append(" ".join(sentence_set))

        for sys_name, policy in systems:
            prediction_words: List[str] = []
            delays: List[float] = []
            global_src_ends: List[float] = []
            for seg_offset, seg_duration, src_ends, sentence in seg_infos:
                prediction_words.extend(sentence.split())
                delays.extend(
                    _delays_for_long_policy(
                        policy=policy,
                        seg_offset=seg_offset,
                        seg_duration=seg_duration,
                        src_ends_local=src_ends,
                        recording_end=recording_end,
                        rng=rng,
                    )
                )
                global_src_ends.extend(seg_offset + src_end for src_end in src_ends)

            row = {
                "source": recording_id,
                "prediction": " ".join(prediction_words),
                "source_length": round(recording_end, 3),
                "delays": delays,
                "elapsed": delays,
            }
            system_rows[sys_name].append(row)
            system_true_latency[sys_name] += _true_latency_long(global_src_ends, delays, recording_end)
            counts[sys_name] += 1

    for sys_name, rows in system_rows.items():
        _write_jsonl(output_dir / f"{sys_name}.jsonl", rows)

    references_path = output_dir / "references.txt"
    segmentation_path = output_dir / "segmentation.json"
    references_unsegmented_path = output_dir / "references_unsegmented.txt"
    references_path.write_text("\n".join(references) + "\n", encoding="utf-8")
    segmentation_path.write_text(json.dumps(segmentation_entries, indent=2) + "\n", encoding="utf-8")
    references_unsegmented_path.write_text("\n".join(references_unsegmented) + "\n", encoding="utf-8")

    manifest = {
        "references": str(references_path.resolve()),
        "references_unsegmented": str(references_unsegmented_path.resolve()),
        "segmentation": str(segmentation_path.resolve()),
        "systems": {
            sys_name: {
                "path": str((output_dir / f"{sys_name}.jsonl").resolve()),
                "true_latency_ms": round(system_true_latency[sys_name] / counts[sys_name], 6),
            }
            for sys_name, _ in systems
        }
    }
    (output_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def build_benchmark(base_dir: Path) -> Dict[str, object]:
    base_dir.mkdir(parents=True, exist_ok=True)
    short_manifest = build_shortform(base_dir / "shortform")
    long_manifest = build_longform(base_dir / "longform")
    benchmark = {
        "shortform": short_manifest,
        "longform": long_manifest,
    }
    manifest_text = json.dumps(benchmark, indent=2) + "\n"
    (base_dir / "benchmark_manifest.json").write_text(
        manifest_text,
        encoding="utf-8",
    )
    (base_dir / "manifest.json").write_text(
        manifest_text,
        encoding="utf-8",
    )
    return benchmark


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Generate the synthetic SimulST latency benchmark.")
    parser.add_argument(
        "output_dir",
        nargs="?",
        default="data/benchmark",
        help="Directory where the generated benchmark will be written.",
    )
    args = parser.parse_args()
    build_benchmark(Path(args.output_dir))


if __name__ == "__main__":
    main()
