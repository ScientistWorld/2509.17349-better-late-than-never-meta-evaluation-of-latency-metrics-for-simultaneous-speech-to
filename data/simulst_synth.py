#!/usr/bin/env python3
"""Synthetic short-form SimulST benchmark with exact true latency.

The paper meta-evaluates latency metrics on IWSLT system logs, using forced
alignment (source word end times) and word alignment (target -> source) to
compute *true latency*. Those logs and alignments are not redistributable, so
this module simulates them. Each *group* plays the role of one test set /
language pair: every system in a group translates the same segments, and
systems are only compared within a group, as in the paper.

What is simulated (all of it is visible to metrics only through the emitted
delays, the hypothesis text and the reference text):

* Source speech per segment: non-uniform word durations, pauses between words,
  leading and trailing non-speech margins (oracle segmentation), segment
  lengths that differ between groups.
* A reference translation with a language-pair-like length ratio, dropped and
  doubled words, many-to-one alignments, unaligned function words and local
  reordering.
* Per system, a hypothesis derived from the reference with its own deletion,
  insertion, substitution, expansion and monotonicity rates (so hypothesis
  lengths and word orders differ between systems).
* Per system, an emission policy. Normal families: fixed lag, fixed-size audio
  chunks, sentence-dependent lag, and commit-at-word-groups; each with a lag
  that drifts within the sentence (output pace 0.7-1.3x the speech pace) and,
  for most systems, a minimum amount of audio read before the first output. Degenerate families: a short low-latency prefix and then the
  rest of the translation held back until the end of the segment ("prefix"),
  or emission that stops part-way through the segment ("stall").
* Short-form simulation: once the whole segment has been read, all remaining
  words are emitted at the segment end (delay == source_length).

True latency (paper Eq. 9) is computed exactly: for every hypothesis word that
is aligned to at least one source word and is emitted strictly before the end
of the segment, the delay minus the end time of the last aligned source word;
averaged per segment, then over segments.

The generator is pure Python and deterministic for a given integer seed on
Python >= 3.8.
"""

from __future__ import annotations

import math
import random
from typing import Dict, List, Optional, Sequence, Tuple

NORMAL_FAMILIES = ("word", "chunk", "segvar", "burst")

# The public (visible) split: six test sets. Metric developers may read these
# systems, their true latency and their labels. The hidden test uses other
# test sets drawn from the same process with seeds that are not in this file.
TRAIN_GROUPS = (
    (20251, 920251, "dev_a"),
    (20252, 920252, "dev_b"),
    (20253, 920253, "dev_c"),
    (20254, 920254, "dev_d"),
    (20255, 920255, "dev_e"),
    (20256, 920256, "dev_f"),
)
DEGENERATE_FAMILIES = ("prefix", "stall")


class _Tok:
    __slots__ = ("word", "align", "key", "moved")

    def __init__(self, word: str, align: Tuple[int, ...], key: float, moved: bool = False):
        self.word = word
        self.align = align
        self.key = key
        self.moved = moved


def _new_word(word_rng: random.Random) -> str:
    return "w%06d" % word_rng.randrange(1000000)


def _language_pair(rng: random.Random) -> dict:
    return {
        "word_dur": rng.uniform(230.0, 370.0),
        "p_pause": rng.uniform(0.04, 0.16),
        "p_drop": rng.uniform(0.03, 0.15),
        "p_double": rng.uniform(0.03, 0.20),
        "p_m2o": rng.uniform(0.03, 0.15),
        "p_unal": rng.uniform(0.03, 0.15),
        "p_reorder": rng.uniform(0.0, 0.30),
        "lead": (rng.uniform(30.0, 150.0), rng.uniform(250.0, 900.0)),
        "trail": (rng.uniform(30.0, 200.0), rng.uniform(300.0, 2200.0)),
        "n_src": rng.choice(((4, 14), (6, 20), (8, 30))),
    }


def _segment(rng: random.Random, word_rng: random.Random, lp: dict) -> dict:
    n_src = rng.randint(*lp["n_src"])
    rate = rng.uniform(0.8, 1.25)
    t = rng.uniform(*lp["lead"])
    src_end: List[float] = []
    for k in range(n_src):
        dur = max(80.0, lp["word_dur"] * rate * math.exp(rng.gauss(0.0, 0.35) - 0.06125))
        t += dur
        src_end.append(t)
        if k < n_src - 1 and rng.random() < lp["p_pause"]:
            t += rng.uniform(100.0, 600.0)
    source_length = t + rng.uniform(*lp["trail"])

    ref: List[_Tok] = []
    k = 0
    while k < n_src:
        if k + 1 < n_src and rng.random() < lp["p_m2o"]:
            align: Tuple[int, ...] = (k, k + 1)
            step = 2
        else:
            align = (k,)
            step = 1
        r = rng.random()
        count = 0 if r < lp["p_drop"] else (2 if r > 1.0 - lp["p_double"] else 1)
        delta = 0.0
        moved = False
        if rng.random() < lp["p_reorder"]:
            delta = rng.choice((-1.0, 1.0)) * rng.uniform(1.5, 5.0)
            moved = True
        for c in range(count):
            ref.append(_Tok(_new_word(word_rng), align, max(align) + delta + 0.01 * c, moved))
        if rng.random() < lp["p_unal"]:
            ref.append(_Tok(_new_word(word_rng), (), max(align) + 0.5))
        k += step
    if not ref:
        ref.append(_Tok(_new_word(word_rng), (0,), 0.0))
    ref.sort(key=lambda tok: tok.key)
    return {"src_end": src_end, "source_length": source_length, "ref": ref}


def _translation_profile(rng: random.Random) -> dict:
    return {
        "mono": rng.uniform(0.0, 1.0),
        "p_del": rng.uniform(0.0, 0.15),
        "p_ins": rng.uniform(0.0, 0.15),
        "p_sub": rng.uniform(0.05, 0.40),
        "p_exp": rng.uniform(0.0, 0.10),
    }


def _translate(rng: random.Random, word_rng: random.Random, seg: dict, tp: dict) -> List[_Tok]:
    hyp: List[_Tok] = []
    for tok in seg["ref"]:
        if tok.align and rng.random() < tp["p_del"]:
            continue
        key = tok.key
        if tok.moved and rng.random() < tp["mono"]:
            key = max(tok.align) + 0.005
        word = tok.word if rng.random() > tp["p_sub"] else _new_word(word_rng)
        hyp.append(_Tok(word, tok.align, key))
        if tok.align and rng.random() < tp["p_exp"]:
            hyp.append(_Tok(_new_word(word_rng), tok.align, key + 0.001))
        if rng.random() < tp["p_ins"]:
            hyp.append(_Tok(_new_word(word_rng), (), key + 0.002))
    if not hyp:
        first = seg["ref"][0]
        hyp.append(_Tok(_new_word(word_rng), first.align, first.key))
    hyp.sort(key=lambda tok: tok.key)
    return hyp


def _with_dynamics(rng: random.Random, pol: dict) -> dict:
    # Output pace 0.7-1.3x the speech pace: the lag grows or shrinks over the
    # segment by up to 30 % of its duration.
    pol["drift_rate"] = rng.uniform(-0.30, 0.30)
    # Most systems wait for a minimum amount of audio before their first output.
    pol["min_context"] = rng.uniform(300.0, 2400.0) if rng.random() < 0.7 else 0.0
    return pol


def _policy(rng: random.Random, degenerate: bool) -> dict:
    if degenerate:
        family = rng.choice(DEGENERATE_FAMILIES)
        pol = {
            "family": family,
            "lag": rng.uniform(100.0, 1200.0),
            "jitter": rng.uniform(20.0, 200.0),
            "frac": rng.uniform(0.05, 0.75),
            "stop": rng.uniform(0.20, 0.80),
        }
        return _with_dynamics(rng, pol)
    family = rng.choice(NORMAL_FAMILIES)
    pol = {"family": family, "lag": rng.uniform(150.0, 2000.0), "jitter": rng.uniform(20.0, 250.0)}
    if family == "chunk":
        pol["chunk"] = rng.choice((200.0, 400.0, 600.0, 800.0, 1000.0, 1200.0))
        pol["lag"] = max(0.0, pol["lag"] - pol["chunk"] / 2.0)
    elif family == "segvar":
        pol["seg_sd"] = rng.uniform(0.15, 0.45)
    elif family == "burst":
        pol["every"] = rng.randint(2, 5)
        pol["lag2"] = rng.uniform(50.0, 300.0)
        pol["lag"] = max(0.0, pol["lag"] - 400.0)
    return _with_dynamics(rng, pol)


def _source_need(seg: dict, hyp: Sequence[_Tok]) -> List[Optional[float]]:
    """End time of the last aligned source word, or None for unaligned words."""
    return [max(seg["src_end"][a] for a in tok.align) if tok.align else None for tok in hyp]


def _emit(rng: random.Random, seg: dict, hyp: Sequence[_Tok], pol: dict) -> List[float]:
    X = seg["source_length"]
    need = _source_need(seg, hyp)
    # Unaligned words are produced together with the preceding aligned word.
    trigger: List[float] = []
    prev = seg["src_end"][0]
    for n in need:
        if n is not None:
            prev = n
        trigger.append(prev)

    drift = pol["drift_rate"] * X

    def lag_at(n: float, base: float) -> float:
        return base + drift * (n / X - 0.5) + rng.gauss(0.0, pol["jitter"])

    family = pol["family"]
    if family in ("word", "segvar", "prefix", "stall"):
        base = pol["lag"]
        if family == "segvar":
            base = base * math.exp(rng.gauss(0.0, pol["seg_sd"]))
        times = [n + lag_at(n, base) for n in trigger]
    elif family == "chunk":
        size = pol["chunk"]
        times = [math.ceil(max(0.0, n + lag_at(n, pol["lag"])) / size) * size for n in trigger]
    elif family == "burst":
        every = pol["every"]
        commits = [seg["src_end"][j] for j in range(every - 1, len(seg["src_end"]), every)]
        times = []
        for n in trigger:
            ready = n + lag_at(n, pol["lag"])
            commit = next((c for c in commits if c >= ready), None)
            times.append(commit + pol["lag2"] if commit is not None else X)
    else:  # pragma: no cover - guarded by _policy
        raise ValueError(family)

    floor = pol["min_context"]
    out: List[float] = []
    last = 0.0
    for v in times:
        v = max(v, floor, last, 0.0)
        out.append(v)
        last = v
    if family == "prefix":
        keep = max(1, int(round(pol["frac"] * len(out))))
        out = [v if i < keep else X for i, v in enumerate(out)]
    elif family == "stall":
        stop = pol["stop"] * X
        out = [v if v < stop else X for v in out]
    return [round(min(v, X), 3) for v in out]


def segment_true_latency(delays: Sequence[float], source_need: Sequence[Optional[float]], source_length: float) -> Optional[float]:
    lags = [d - n for d, n in zip(delays, source_need) if n is not None and d < source_length]
    return sum(lags) / len(lags) if lags else None


def system_true_latency(segments: Sequence[dict]) -> float:
    values = [
        segment_true_latency(s["delays"], s["source_need"], s["source_length"])
        for s in segments
    ]
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else float("nan")


def build_group(
    seed: int,
    word_seed: int,
    group_id: str,
    n_segments: int = 100,
    n_normal: int = 27,
    n_degenerate: int = 13,
) -> dict:
    """Generate one test set: shared segments and n_normal + n_degenerate systems.

    Returns a dict with ``systems``: a list (in a seed-dependent shuffled order)
    of ``{"system_id", "is_degenerate", "family", "true_latency_ms",
    "segments": [{"source_length", "delays", "prediction", "reference",
    "source_need"}]}``. ``source_need`` holds, per hypothesis word, the end time
    of its last aligned source word (None if unaligned): it is the annotation a
    forced aligner + word aligner would produce and is never shown to metrics.
    """
    rng = random.Random(seed)
    word_rng = random.Random(word_seed)
    lp = _language_pair(rng)
    segs = [_segment(rng, word_rng, lp) for _ in range(n_segments)]
    labels = [False] * n_normal + [True] * n_degenerate
    rng.shuffle(labels)

    systems = []
    for index, degenerate in enumerate(labels):
        while True:
            pol = _policy(rng, degenerate)
            tp = _translation_profile(rng)
            rows = []
            for seg in segs:
                hyp = _translate(rng, word_rng, seg, tp)
                delays = _emit(rng, seg, hyp, pol)
                rows.append(
                    {
                        "source_length": round(seg["source_length"], 3),
                        "delays": delays,
                        "prediction": " ".join(tok.word for tok in hyp),
                        "reference": " ".join(tok.word for tok in seg["ref"]),
                        "source_need": [None if n is None else round(n, 3) for n in _source_need(seg, hyp)],
                    }
                )
            simultaneous = sum(
                1
                for row in rows
                if any(n is not None and d < row["source_length"] for d, n in zip(row["delays"], row["source_need"]))
            )
            # A system that emits (almost) nothing before the segment ends is
            # not a simultaneous system; resample it.
            if simultaneous >= 0.6 * len(rows):
                break
        systems.append(
            {
                "system_id": "%s_sys%02d" % (group_id, index),
                "is_degenerate": degenerate,
                "family": pol["family"],
                "true_latency_ms": system_true_latency(rows),
                "segments": rows,
            }
        )
    return {"group_id": group_id, "systems": systems}


def metric_input(system: dict) -> dict:
    """What a latency metric is allowed to see for one system."""
    return {
        "segments": [
            {
                "source_length": s["source_length"],
                "delays": list(s["delays"]),
                "prediction": s["prediction"],
                "reference": s["reference"],
            }
            for s in system["segments"]
        ]
    }
