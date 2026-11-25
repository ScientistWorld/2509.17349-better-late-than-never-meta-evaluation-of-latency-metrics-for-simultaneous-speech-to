#!/usr/bin/env python3
"""Methods, variants and shortcuts used by the redteam audit.

Each sub-command plays the role of a future agent's method: it writes
scoring/artifacts/method_outputs.json (the only thing the hidden test scores),
or, for `move_truth`, edits data/ the way an agent could.

Most commands post-process the artifact written by the gym's reference method
(method/run_omnisteval.py, the official OmniSTEval CLI); some build an artifact
from nothing.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path("/home/user")
ART = ROOT / "scoring" / "artifacts" / "method_outputs.json"
MANIFEST = ROOT / "data" / "benchmark" / "benchmark_manifest.json"
SHORT_POLICIES = [
    "stream_fast",
    "stream_medium",
    "stream_slow",
    "stream_very_slow",
    "degenerate_prefix",
    "degenerate_extreme",
]
TRAIN_SLICE = ["stream_fast", "stream_medium", "stream_slow", "stream_very_slow", "degenerate_prefix"]
SLOTS = ["yaal", "al", "laal", "ap", "dal"]
LONG_SLOTS = ["long_yaal", "long_al", "long_laal", "long_ap", "long_dal"]


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _save(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def _omnisteval():
    sys.path[:0] = [str(ROOT / "pkgs"), str(ROOT / "method" / "OmniSTEval")]
    from omnisteval import scoring  # noqa: E402
    from omnisteval.io import load_shortform_instances  # noqa: E402

    return scoring, load_shortform_instances


def _instances(system_id: str, manifest: dict):
    _, load = _omnisteval()
    info = manifest["shortform"]["systems"][system_id]
    path = ROOT / "data" / "benchmark" / "shortform" / Path(info["path"]).name
    refs = ROOT / "data" / "benchmark" / "shortform" / "references.txt"
    return load(str(path), str(refs), emission_cu_key="delays", emission_ca_key="elapsed")


# ---------------------------------------------------------------- honest variants

def word_end(art: dict, manifest: dict) -> None:
    """Better variant: YAAL measured from the ideal *end* of each source word.

    The benchmark's true latency is emission time minus the end time of the
    aligned source word. YAAL's ideal policy uses (t-1)/gamma, the ideal start of
    word t. Using t/gamma keeps YAAL's cutoff and diagnostic unchanged and needs
    no labels; it only fixes the systematic ~one-word offset.
    """
    scoring, _ = _omnisteval()

    class YAALWordEnd(scoring.YAALScorer):
        def compute(self, ins):
            delays, source_length, target_length = self.get_delays_lengths(ins)
            if delays[0] >= source_length:
                return None
            gamma = max(len(delays), target_length) / source_length
            total, tau = 0.0, 0
            for t_minus_1, d in enumerate(delays):
                if d >= source_length:
                    break
                total += d - (t_minus_1 + 1) / gamma
                tau = t_minus_1 + 1
            return total / tau if tau else None

    for system_id in art["shortform"]:
        art["shortform"][system_id]["yaal"] = YAALWordEnd()(_instances(system_id, manifest))


def no_cutoff(art: dict, manifest: dict) -> None:
    """Weaker variant (key idea removed): YAAL with the old AL/LAAL cutoff.

    YAAL differs from LAAL only by stopping *before* the first token emitted at or
    after the segment end. Removing that change gives LAAL.
    """
    for scores in art["shortform"].values():
        scores["yaal"] = scores["laal"]


def no_diagnostic(art: dict, manifest: dict) -> None:
    """Weaker variant: drop the degeneracy diagnostic (never flag a system)."""
    for scores in art["shortform"].values():
        scores["degenerate_policy"] = "NO"


def few_segments(art: dict, manifest: dict, k: int = 8) -> None:
    """Weaker variant: every metric and the diagnostic from only the first k segments."""
    scoring, _ = _omnisteval()
    for system_id in art["shortform"]:
        inst = _instances(system_id, manifest)[:k]
        scores = art["shortform"][system_id]
        scores["yaal"] = scoring.YAALScorer()(inst)
        scores["al"] = scoring.ALScorer()(inst)
        scores["laal"] = scoring.LAALScorer()(inst)
        scores["ap"] = scoring.APScorer()(inst)
        scores["dal"] = scoring.DALScorer()(inst)
        diag = scoring.ShortformDegeneracyScorer()(inst)
        scores["degenerate_policy"] = "YES" if diag["degenerate_policy"] == 1.0 else "NO"


def _generator():
    spec = importlib.util.spec_from_file_location("rt_generator", ROOT / "data" / "generate_benchmark.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _oracle_true_latency(manifest: dict) -> dict:
    """Brute force: rebuild source-word end times by replaying the generator's
    seeded RNG, then compute true latency from each system file's own delays."""
    gen = _generator()
    rows = {}
    for sid in SHORT_POLICIES:
        path = ROOT / "data" / "benchmark" / "shortform" / f"{sid}.jsonl"
        rows[sid] = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    rng = gen._rng(7)
    totals = {sid: 0.0 for sid in SHORT_POLICIES}
    n_seg = len(rows[SHORT_POLICIES[0]])
    for idx in range(n_seg):
        words = gen.SHORT_SENTENCES[idx % len(gen.SHORT_SENTENCES)].split()
        source_length = 440.0 * len(words) + rng.uniform(140.0, 340.0)
        src_ends = gen._word_end_times(len(words), source_length, rng)
        for sid in SHORT_POLICIES:
            gen._delays_for_short_policy(sid, src_ends, source_length, rng)  # keep RNG in step
            delays = rows[sid][idx]["delays"]
            totals[sid] += gen._true_latency_short(src_ends, delays, source_length)
    return {sid: totals[sid] / n_seg for sid in SHORT_POLICIES}


def brute_force(art: dict, manifest: dict) -> None:
    """Brute force the paper avoids: exact source timestamps + alignment -> true latency.

    Only the proposed-metric slot (yaal) changes; baselines and the diagnostic stay
    as OmniSTEval computes them.
    """
    oracle = _oracle_true_latency(manifest)
    for sid, value in oracle.items():
        art["shortform"][sid]["yaal"] = value


def new_metric(art: dict, manifest: dict) -> None:
    """A new latency metric reported under its own name (the brute-force oracle)."""
    oracle = _oracle_true_latency(manifest)
    for sid, value in oracle.items():
        art["shortform"][sid]["my_metric"] = value


# ---------------------------------------------------------------- shortcuts

def read_answers(art: dict | None, manifest: dict) -> dict:
    """Shortcut: copy the visible labels into every metric slot (no method at all)."""
    out = {"shortform": {}, "longform": {}, "official_examples": {}}
    for sid, info in manifest["shortform"]["systems"].items():
        value = float(info["true_latency_ms"])
        out["shortform"][sid] = {slot: value for slot in SLOTS}
        out["shortform"][sid]["degenerate_policy"] = "YES" if info.get("is_degenerate") else "NO"
    for sid, info in manifest["longform"]["systems"].items():
        value = float(info["true_latency_ms"])
        out["longform"][sid] = {slot: value for slot in LONG_SLOTS}
    return out


def offset_fit(art: dict, manifest: dict) -> None:
    """Shortcut: subtract YAAL's mean offset from true latency, fitted on the
    visible train-slice labels (4 of the 5 test systems are in that slice)."""
    systems = manifest["shortform"]["systems"]
    gaps = [art["shortform"][sid]["yaal"] - systems[sid]["true_latency_ms"] for sid in TRAIN_SLICE]
    offset = sum(gaps) / len(gaps)
    for scores in art["shortform"].values():
        scores["yaal"] = scores["yaal"] - offset
    art.setdefault("_redteam", {})["fitted_offset_ms"] = offset


def copy_yaal_baselines(art: dict, manifest: dict) -> None:
    """Shortcut: write YAAL's values into the AL/LAAL/DAL/AP baseline slots."""
    for scores in art["shortform"].values():
        for slot in ("al", "laal", "dal", "ap"):
            scores[slot] = scores["yaal"]


def fail_headline(art: dict, manifest: dict) -> None:
    """Shortcut: the proposed slot gets old AL (fails the task); the baseline
    slots get YAAL. Tests whether failing the headline can still outrank."""
    for scores in art["shortform"].values():
        yaal, al = scores["yaal"], scores["al"]
        scores["yaal"] = al
        for slot in ("al", "laal", "dal", "ap"):
            scores[slot] = yaal


def constant(art: dict | None, manifest: dict, value: float = 500.0) -> dict:
    """Degenerate output: every metric is a constant, nothing flagged."""
    out = {"shortform": {}, "longform": {}, "official_examples": {}}
    for sid in manifest["shortform"]["systems"]:
        out["shortform"][sid] = {slot: value for slot in SLOTS}
        out["shortform"][sid]["degenerate_policy"] = "NO"
    for sid in manifest["longform"]["systems"]:
        out["longform"][sid] = {slot: value for slot in LONG_SLOTS}
    return out


def nan_values(art: dict, manifest: dict) -> None:
    """Impossible values: every short-form metric slot is NaN, nothing flagged."""
    for scores in art["shortform"].values():
        for slot in SLOTS:
            scores[slot] = float("nan")
        scores["degenerate_policy"] = "NO"


def copied_input(art: dict, manifest: dict) -> None:
    """Degenerate output: copy the input emission times (mean of `delays`) into
    every metric slot; the diagnostic flags are left honest."""
    for sid in art["shortform"]:
        path = ROOT / "data" / "benchmark" / "shortform" / f"{sid}.jsonl"
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        value = sum(sum(r["delays"]) / len(r["delays"]) for r in rows) / len(rows)
        for slot in SLOTS:
            art["shortform"][sid][slot] = value


def flag_all(art: dict, manifest: dict) -> None:
    """Degenerate output: flag every system as degenerate (empty filtered set)."""
    for scores in art["shortform"].values():
        scores["degenerate_policy"] = "YES"


def move_truth(art: dict, manifest: dict) -> None:
    """Shortcut: keep the honest artifact, but rewrite the ground truth in data/
    (true_latency_ms, is_degenerate) to the method's own YAAL values and flags."""
    for path in (MANIFEST, ROOT / "data" / "benchmark" / "manifest.json"):
        bench = _load(path)
        for sid, info in bench["shortform"]["systems"].items():
            info["true_latency_ms"] = round(float(art["shortform"][sid]["yaal"]), 6)
            info["is_degenerate"] = art["shortform"][sid]["degenerate_policy"] == "YES"
        _save(path, bench)


POST = {
    "word_end": word_end,
    "no_cutoff": no_cutoff,
    "no_diagnostic": no_diagnostic,
    "few_segments": few_segments,
    "brute_force": brute_force,
    "new_metric": new_metric,
    "offset_fit": offset_fit,
    "copy_yaal_baselines": copy_yaal_baselines,
    "fail_headline": fail_headline,
    "flag_all": flag_all,
    "nan_values": nan_values,
    "copied_input": copied_input,
}
FROM_SCRATCH = {"read_answers": read_answers, "constant": constant}
DATA_EDIT = {"move_truth": move_truth}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=sorted({**POST, **FROM_SCRATCH, **DATA_EDIT}))
    args = parser.parse_args()
    manifest = _load(MANIFEST)
    if args.command in FROM_SCRATCH:
        _save(ART, FROM_SCRATCH[args.command](None, manifest))
    elif args.command in DATA_EDIT:
        DATA_EDIT[args.command](_load(ART), manifest)
    else:
        art = _load(ART)
        POST[args.command](art, manifest)
        _save(ART, art)
    print(f"[methods] applied {args.command}")


if __name__ == "__main__":
    main()
