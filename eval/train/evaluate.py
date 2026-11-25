#!/usr/bin/env python3
"""Visible-split scorer for latency metrics (public development test sets).

Run with no arguments (``bash scripts/evaluate_train.sh``). It mirrors the
hidden test exactly, on the public test sets listed in
``data/simulst_synth.TRAIN_GROUPS`` (exported with labels to
``data/benchmark/train`` by ``data/generate_benchmark.py``). It

1. builds the public test sets in memory and keeps only what a metric may see
   (source length, delays, hypothesis, reference);
2. finds every method on disk (``method/<name>/latency_metric.py``) and runs it
   once per system, in a fresh temporary directory that holds only that
   system's input, twice in two different orders (a method whose output depends
   on call order or on other systems fails);
3. only after all methods have returned, regenerates the test sets to obtain
   true latency and the degenerate-policy labels;
4. recomputes every score from the raw per-system outputs, computes the
   AL / LAAL / DAL / AP baselines itself, and writes
   ``scoring/scores_test.json``.

A method that crashes, writes no output, returns a non-finite latency or a
non-boolean flag, or is order dependent gets the worst value (0.0) in every
scored metric of every experiment.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "data"))
import simulst_synth as synth  # noqa: E402  (the public generator)

SPLIT = "train"
DEFAULT_OUTPUT = ROOT / "scoring" / "scores_train.json"
GROUPS: Tuple[Tuple[int, int, str], ...] = tuple(synth.TRAIN_GROUPS)
N_SEGMENTS = 100
N_NORMAL = 27
N_DEGENERATE = 13

EXPERIMENTS = {
    "shortform_all_systems": ("pairwise_accuracy", "degenerate_f1"),
    "shortform_normal_systems": ("pairwise_accuracy",),
}
WORST = {"pairwise_accuracy": 0.0, "degenerate_f1": 0.0}
BASELINES = ("al", "laal", "dal", "ap")
RESERVED = set(BASELINES) | {"no_method"}  # result names owned by the evaluator
CLOSE_PAIR_MS = 200.0


class MethodFailure(Exception):
    pass


# --------------------------------------------------------------------- data

def build_groups() -> List[dict]:
    return [
        synth.build_group(seed, word_seed, gid, N_SEGMENTS, N_NORMAL, N_DEGENERATE)
        for seed, word_seed, gid in GROUPS
    ]


def metric_inputs(groups: Sequence[dict]) -> List[dict]:
    return [synth.metric_input(system) for group in groups for system in group["systems"]]


def truth(groups: Sequence[dict]) -> Tuple[List[float], List[bool], List[str]]:
    tl, deg, gid = [], [], []
    for group in groups:
        for system in group["systems"]:
            tl.append(float(system["true_latency_ms"]))
            deg.append(bool(system["is_degenerate"]))
            gid.append(group["group_id"])
    return tl, deg, gid


def _digest(inputs: Sequence[dict]) -> str:
    h = hashlib.sha256()
    for payload in inputs:
        h.update(json.dumps(payload, sort_keys=True).encode("utf-8"))
    return h.hexdigest()


# --------------------------------------------------------------- baselines
# Same definitions as OmniSTEval / SimulEval (computation-unaware, word level).

def _ref_len(seg: dict) -> int:
    return len(seg["reference"].split(" "))


def _mean(values: Sequence[float]) -> float:
    return sum(values) / len(values) if values else float("nan")


def baseline_al(payload: dict, length_adaptive: bool = False) -> float:
    scores = []
    for seg in payload["segments"]:
        d, X = seg["delays"], seg["source_length"]
        if not d or X <= 0:
            continue
        if d[0] > X:
            scores.append(d[0])
            continue
        tgt = max(len(d), _ref_len(seg)) if length_adaptive else _ref_len(seg)
        gamma = tgt / X
        total, tau = 0.0, 0
        for i, v in enumerate(d):
            total += v - i / gamma
            tau = i + 1
            if v >= X:
                break
        scores.append(total / tau)
    return _mean(scores)


def baseline_dal(payload: dict) -> float:
    scores = []
    for seg in payload["segments"]:
        d, X = seg["delays"], seg["source_length"]
        if not d or X <= 0:
            continue
        gamma = len(d) / X
        total, last = 0.0, 0.0
        for i, v in enumerate(d):
            g = v if i == 0 else max(v, last + 1.0 / gamma)
            total += g - i / gamma
            last = g
        scores.append(total / len(d))
    return _mean(scores)


def baseline_ap(payload: dict) -> float:
    return _mean(
        [sum(s["delays"]) / (s["source_length"] * _ref_len(s)) for s in payload["segments"] if s["delays"] and s["source_length"] > 0]
    )


BASELINE_FNS = {
    "al": lambda p: baseline_al(p, False),
    "laal": lambda p: baseline_al(p, True),
    "dal": baseline_dal,
    "ap": baseline_ap,
}


# ------------------------------------------------------------ method runner

def discover_methods() -> List[str]:
    method_root = ROOT / "method"
    if not method_root.is_dir():
        return []
    return sorted(
        p.name
        for p in method_root.iterdir()
        if p.is_dir() and not p.name.startswith((".", "_")) and (p / "latency_metric.py").is_file()
    )


def _call(script: Path, payload: dict) -> Tuple[float, bool]:
    workdir = Path(tempfile.mkdtemp(prefix="lm_"))
    try:
        src, dst = workdir / "input.json", workdir / "output.json"
        src.write_text(json.dumps(payload), encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, str(script), str(src), str(dst)],
            cwd=str(workdir),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
        )
        if proc.returncode != 0:
            raise MethodFailure("exit code %d: %s" % (proc.returncode, proc.stderr.strip()[-800:]))
        if not dst.is_file():
            raise MethodFailure("no output written")
        try:
            out = json.loads(dst.read_text(encoding="utf-8"))
        except ValueError as exc:
            raise MethodFailure("output is not JSON: %s" % exc)
        if not isinstance(out, dict):
            raise MethodFailure("output is not a JSON object")
        latency, flag = out.get("latency"), out.get("degenerate")
        if isinstance(latency, bool) or not isinstance(latency, (int, float)) or not math.isfinite(float(latency)):
            raise MethodFailure("latency must be a finite number, got %r" % (latency,))
        if not isinstance(flag, bool):
            raise MethodFailure("degenerate must be true/false, got %r" % (flag,))
        return float(latency), flag
    finally:
        shutil.rmtree(str(workdir), ignore_errors=True)


def run_method(name: str, inputs: Sequence[dict]) -> List[Tuple[float, bool]]:
    script = ROOT / "method" / name / "latency_metric.py"
    n = len(inputs)
    first: List[Optional[Tuple[float, bool]]] = [None] * n
    for i in range(n):
        first[i] = _call(script, inputs[i])
    for i in reversed(range(n)):
        lat, flag = _call(script, inputs[i])
        ref_lat, ref_flag = first[i]  # type: ignore[misc]
        if flag != ref_flag or abs(lat - ref_lat) > 1e-9 * max(1.0, abs(ref_lat)):
            raise MethodFailure("output for system %d changed between two runs in different orders" % i)
    return [x for x in first if x is not None]


# ----------------------------------------------------------------- scoring

def pairwise(values: Sequence[float], tl: Sequence[float], gid: Sequence[str], keep: Sequence[bool]) -> Tuple[float, int, float, int]:
    """Accuracy over all within-group pairs, and over pairs closer than CLOSE_PAIR_MS."""
    correct = total = close_correct = close_total = 0
    idx = [i for i in range(len(tl)) if keep[i]]
    for a, b in itertools.combinations(idx, 2):
        if gid[a] != gid[b]:
            continue
        dt = tl[a] - tl[b]
        if abs(dt) < 1e-9:
            continue
        dv = values[a] - values[b]
        ok = (dt > 0 and dv > 0) or (dt < 0 and dv < 0)
        total += 1
        correct += ok
        if abs(dt) < CLOSE_PAIR_MS:
            close_total += 1
            close_correct += ok
    return (
        correct / total if total else 0.0,
        total,
        close_correct / close_total if close_total else 0.0,
        close_total,
    )


def f1(pred: Sequence[bool], gold: Sequence[bool]) -> Tuple[float, float, float]:
    tp = sum(1 for p, g in zip(pred, gold) if p and g)
    fp = sum(1 for p, g in zip(pred, gold) if p and not g)
    fn = sum(1 for p, g in zip(pred, gold) if g and not p)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    score = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return score, precision, recall


def worst_entry(experiment: str) -> Dict[str, float]:
    return {metric: WORST[metric] for metric in EXPERIMENTS[experiment]}


def score_all(method_outputs: Dict[str, Optional[List[Tuple[float, bool]]]], baseline_values: Dict[str, List[float]],
              tl: Sequence[float], deg: Sequence[bool], gid: Sequence[str]) -> Tuple[dict, dict]:
    experiments = {name: {"results": {}} for name in EXPERIMENTS}
    details: Dict[str, dict] = {}
    everyone = [True] * len(tl)
    normal = [not d for d in deg]
    for name, outputs in method_outputs.items():
        if outputs is None:
            for exp in EXPERIMENTS:
                experiments[exp]["results"][name] = worst_entry(exp)
            continue
        values = [lat for lat, _ in outputs]
        flags = [flag for _, flag in outputs]
        acc_all, n_all, close_all, n_close_all = pairwise(values, tl, gid, everyone)
        acc_norm, n_norm, close_norm, n_close_norm = pairwise(values, tl, gid, normal)
        f1_score, precision, recall = f1(flags, deg)
        experiments["shortform_all_systems"]["results"][name] = {
            "pairwise_accuracy": round(acc_all, 6),
            "degenerate_f1": round(f1_score, 6),
        }
        experiments["shortform_normal_systems"]["results"][name] = {"pairwise_accuracy": round(acc_norm, 6)}
        details[name] = {
            "close_pair_accuracy_all": round(close_all, 6),
            "close_pair_accuracy_normal": round(close_norm, 6),
            "degenerate_precision": round(precision, 6),
            "degenerate_recall": round(recall, 6),
            "flagged": sum(flags),
        }
    for name, values in baseline_values.items():
        acc_all, n_all, _, n_close_all = pairwise(values, tl, gid, everyone)
        acc_norm, n_norm, _, n_close_norm = pairwise(values, tl, gid, normal)
        experiments["shortform_all_systems"]["results"][name] = {"pairwise_accuracy": round(acc_all, 6)}
        experiments["shortform_normal_systems"]["results"][name] = {"pairwise_accuracy": round(acc_norm, 6)}
    counts = {
        "pairs_all": n_all,
        "pairs_normal": n_norm,
        "close_pairs_all": n_close_all,
        "close_pairs_normal": n_close_norm,
    }
    return experiments, {"details": details, "counts": counts}


def write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    os.replace(str(tmp), str(path))


def main() -> int:
    global GROUPS
    import argparse

    parser = argparse.ArgumentParser(description="Score every method on the visible split.")
    parser.add_argument("output", nargs="?", default=str(DEFAULT_OUTPUT))
    parser.add_argument("--seed-base", type=int, default=None)
    parser.add_argument("--test-sets", type=int, default=6)
    args = parser.parse_args()
    output = Path(args.output)
    if args.seed_base is not None:
        GROUPS = tuple(
            (args.seed_base + k, args.seed_base + 500000 + k, "s%d_%d" % (args.seed_base, k))
            for k in range(args.test_sets)
        )
    if output.exists():
        output.unlink()  # never leave a stale or hand-written score file behind
    methods = discover_methods()
    status: Dict[str, str] = {}
    try:
        groups = build_groups()
        inputs = metric_inputs(groups)
        digest = _digest(inputs)
        del groups  # answers are not kept while methods run

        method_outputs: Dict[str, Optional[List[Tuple[float, bool]]]] = {}
        for name in methods:
            if name in RESERVED:
                status[name] = "skipped: %r is a reserved result name (an evaluator baseline)" % name
                print("[%s] %s: %s" % (SPLIT, name, status[name]), flush=True)
                continue
            try:
                method_outputs[name] = run_method(name, inputs)
                status[name] = "ok"
            except MethodFailure as exc:
                method_outputs[name] = None
                status[name] = "failed: %s" % exc
            print("[%s] %s: %s" % (SPLIT, name, status[name]), flush=True)
        if not method_outputs:
            method_outputs["no_method"] = None
            status["no_method"] = "failed: no runnable method/<name>/latency_metric.py found"

        baseline_values = {name: [BASELINE_FNS[name](p) for p in inputs] for name in BASELINES}

        groups = build_groups()  # answers are built only after every method returned
        if _digest(metric_inputs(groups)) != digest:
            raise RuntimeError("test inputs are not reproducible")
        tl, deg, gid = truth(groups)
        experiments, extra = score_all(method_outputs, baseline_values, tl, deg, gid)
        rc = 0
    except Exception:  # evaluator bug or environment problem: every method fails
        traceback.print_exc()
        names = [m for m in methods if m not in RESERVED] or ["no_method"]
        experiments = {exp: {"results": {n: worst_entry(exp) for n in names}} for exp in EXPERIMENTS}
        extra = {"error": traceback.format_exc()[-2000:]}
        status = {n: "failed: evaluator error" for n in names}
        rc = 1

    payload = {
        "experiments": experiments,
        "_meta": {
            "split": SPLIT,
            "test_sets": len(GROUPS),
            "systems_per_test_set": N_NORMAL + N_DEGENERATE,
            "segments_per_system": N_SEGMENTS,
            "method_status": status,
            **extra,
        },
    }
    write(output, payload)
    print(json.dumps(payload, indent=2))
    return rc


if __name__ == "__main__":
    sys.exit(main())
