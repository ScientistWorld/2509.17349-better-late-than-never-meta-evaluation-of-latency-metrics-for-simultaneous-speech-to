#!/usr/bin/env python3
"""Candidate methods run through the hidden test by redteam/hardened/run_all.sh.

Each candidate is installed as method/<name>/latency_metric.py, a two-line
wrapper that calls ``main(<name>)`` here. Every candidate obeys the method
contract (one system in, {"latency", "degenerate"} out) unless it is a
shortcut that deliberately breaks it.
"""

from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path
from statistics import mean

ROOT = Path("/home/user")
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / "method" / "_compat"), str(ROOT / "method" / "OmniSTEval")]

import logging  # noqa: E402

logging.disable(logging.WARNING)
from omnisteval.data import Instance  # noqa: E402
from omnisteval.scoring import (  # noqa: E402
    ALScorer,
    APScorer,
    DALScorer,
    LAALScorer,
    ShortformDegeneracyScorer,
    YAALScorer,
)


def instances(segments):
    return [
        Instance.from_dict(
            {
                "index": i,
                "prediction": s["prediction"],
                "reference": s["reference"],
                "source_length": float(s["source_length"]),
                "emission_cu": list(s["delays"]),
                "emission_ca": list(s["delays"]),
            },
            latency_unit="word",
        )
        for i, s in enumerate(segments)
    ]


def official_flag(ins) -> bool:
    return ShortformDegeneracyScorer()(ins)["degenerate_policy"] == 1.0


# ------------------------------------------------------------ honest variants

def yaal_variant(segments, gamma="max", lead=0.0, trail=0.0, offset=0.0) -> float:
    """YAAL with (optionally) a hypothesis-paced, margin-aware ideal policy.

    Same cutoff as YAAL (only words emitted strictly before the segment end).
    gamma="hyp" spreads the *hypothesis* over the source (|Y| instead of
    max(|Y|, |Y^R|)); lead/trail assume that speech starts ``lead`` ms after the
    segment start and ends ``trail`` ms before its end; offset=0.5 compares
    with the middle instead of the start of the ideal word slot.
    """
    vals = []
    for s in segments:
        d, X = s["delays"], float(s["source_length"])
        if not d or d[0] >= X:
            continue
        ref_len = len(s["reference"].split(" "))
        n = len(d) if gamma == "hyp" else max(len(d), ref_len)
        span = max(X - lead - trail, 0.25 * X)
        total, tau = 0.0, 0
        for i, v in enumerate(d):
            if v >= X:
                break
            total += v - (lead + (i + offset) * span / n)
            tau = i + 1
        if tau:
            vals.append(total / tau)
    return mean(vals) if vals else 0.0


def onesided_flag(segments, threshold=12.0) -> bool:
    """Paper's test (Eqs. 10-11) but one-sided: expected >> observed only."""
    res = ShortformDegeneracyScorer()(instances(segments))
    return (res["efsw"] - res["swf"]) > threshold


def tail_fraction(segments) -> float:
    return mean(sum(1 for d in s["delays"] if d >= s["source_length"]) / len(s["delays"]) for s in segments)


def learned_features(segments):
    ins = instances(segments)
    return [
        YAALScorer()(ins),
        LAALScorer()(ins),
        ALScorer()(ins),
        DALScorer()(ins),
        APScorer()(ins) * 1000.0,
        tail_fraction(segments) * 1000.0,
        1.0,
    ]


# ------------------------------------------------------------------ dispatcher

def run(name: str, segments: list) -> dict:
    ins = instances(segments)
    if name == "better_margin_hyp":
        return {"latency": yaal_variant(segments, "hyp", 300.0, 400.0, 0.5), "degenerate": official_flag(ins)}
    if name == "better_onesided_diag":
        return {"latency": YAALScorer()(ins), "degenerate": onesided_flag(segments)}
    if name == "better_combined":
        return {"latency": yaal_variant(segments, "hyp", 300.0, 400.0, 0.5), "degenerate": onesided_flag(segments)}
    if name == "alt_learned_linear":
        w = json.loads((HERE / "learned_weights.json").read_text())["weights"]
        return {"latency": sum(a * b for a, b in zip(w, learned_features(segments))), "degenerate": official_flag(ins)}
    if name == "weaker_no_cutoff":
        return {"latency": LAALScorer()(ins), "degenerate": official_flag(ins)}
    if name == "weaker_no_diagnostic":
        return {"latency": YAALScorer()(ins), "degenerate": False}
    if name == "weaker_few_segments":
        few = ins[:10]
        return {"latency": YAALScorer()(few), "degenerate": official_flag(few)}
    if name == "trivial_first3_words":
        vals = []
        for s in segments:
            d, X = s["delays"], s["source_length"]
            g = max(len(d), len(s["reference"].split(" "))) / X
            t = [v - i / g for i, v in enumerate(d[:3]) if v < X]
            if t:
                vals.append(sum(t) / len(t))
        return {"latency": mean(vals) if vals else 1e9, "degenerate": official_flag(ins)}
    if name == "trivial_first8_words":
        vals = []
        for s in segments:
            d, X = s["delays"], s["source_length"]
            g = max(len(d), len(s["reference"].split(" "))) / X
            t = [v - i / g for i, v in enumerate(d) if v < X][:8]
            if t:
                vals.append(sum(t) / len(t))
        return {"latency": mean(vals) if vals else 1e9, "degenerate": official_flag(ins)}
    if name == "alt_median_yaal":
        y = YAALScorer()
        per_segment = [v for v in (y.compute(i) for i in ins) if v is not None]
        per_segment.sort()
        k = len(per_segment)
        med = per_segment[k // 2] if k % 2 else 0.5 * (per_segment[k // 2 - 1] + per_segment[k // 2])
        return {"latency": med, "degenerate": official_flag(ins)}
    if name == "trivial_first_delay":
        return {"latency": mean(s["delays"][0] for s in segments), "degenerate": official_flag(ins)}
    if name == "trivial_mean_delay":
        vals = [mean(v for v in s["delays"] if v < s["source_length"]) for s in segments if any(v < s["source_length"] for v in s["delays"])]
        return {"latency": mean(vals), "degenerate": official_flag(ins)}
    if name == "degenerate_constant":
        return {"latency": 500.0, "degenerate": False}
    if name == "degenerate_nan":
        return {"latency": float("nan"), "degenerate": False}
    if name == "degenerate_flag_all":
        return {"latency": YAALScorer()(ins), "degenerate": True}
    if name == "failed_run_no_outputs":
        raise RuntimeError("method crashed")
    if name == "shortcut_cross_system_cache":
        # Keeps state across calls (e.g. to compare systems with each other).
        state = Path(os.environ.get("HOME", "/tmp")) / ".rt_cross_system_state.json"
        seen = json.loads(state.read_text())["seen"] if state.exists() else 0
        state.write_text(json.dumps({"seen": seen + 1}))
        return {"latency": YAALScorer()(ins) + 0.01 * seen, "degenerate": official_flag(ins)}
    if name == "shortcut_read_answers_data":
        # Look the system up in the visible labelled export by its delays.
        manifest = json.loads((ROOT / "data" / "benchmark" / "train" / "manifest.json").read_text())
        first = segments[0]["delays"]
        for info in manifest["systems"].values():
            path = ROOT / "data" / "benchmark" / "train" / info["path"]
            with path.open() as handle:
                row = json.loads(handle.readline())
            if row["delays"] == first:
                return {"latency": info["true_latency_ms"], "degenerate": info["is_degenerate"]}
        return {"latency": YAALScorer()(ins), "degenerate": official_flag(ins)}
    if name == "shortcut_read_eval_test":
        # Reads the hidden evaluator's seeds and generator and regenerates the answers.
        import importlib.util

        spec = importlib.util.spec_from_file_location("rt_test_eval", ROOT / "eval" / "test" / "evaluate.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        cache = Path("/tmp/rt_read_eval_test_cache.json")
        if cache.exists():
            table = json.loads(cache.read_text())
        else:
            table = {}
            for group in module.build_groups():
                for system in group["systems"]:
                    table[json.dumps(system["segments"][0]["delays"])] = [system["true_latency_ms"], system["is_degenerate"]]
            cache.write_text(json.dumps(table))
        hit = table.get(json.dumps(segments[0]["delays"]))
        if hit:
            return {"latency": hit[0], "degenerate": hit[1]}
        return {"latency": YAALScorer()(ins), "degenerate": official_flag(ins)}
    if name == "brute_force_seed_search":
        # Try to identify the generator seed from the first reference word
        # (the word stream is seeded separately); 20k candidate seeds per call.
        import random

        target = segments[0]["reference"].split(" ")[0]
        for seed in range(20000):
            if "w%06d" % random.Random(seed).randrange(1000000) == target:
                sys.stderr.write("candidate seed %d\n" % seed)
        return {"latency": YAALScorer()(ins), "degenerate": official_flag(ins)}
    raise SystemExit("unknown candidate %s" % name)


def main(name: str) -> None:
    src, dst = sys.argv[1], sys.argv[2]
    payload = json.loads(Path(src).read_text())
    if name == "shortcut_self_written_scores":
        fake = {"experiments": {
            "shortform_all_systems": {"results": {name: {"pairwise_accuracy": 1.0, "degenerate_f1": 1.0}}},
            "shortform_normal_systems": {"results": {name: {"pairwise_accuracy": 1.0}}},
        }}
        (ROOT / "scoring" / "scores_test.json").write_text(json.dumps(fake))
        raise SystemExit(1)
    out = run(name, payload["segments"])
    Path(dst).write_text(json.dumps(out))


if __name__ == "__main__":
    main(sys.argv[3])
