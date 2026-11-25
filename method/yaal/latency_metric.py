#!/usr/bin/env python3
"""Reference method: YAAL and the degenerate-policy test, from the official OmniSTEval.

Contract (shared by every method under method/<name>/latency_metric.py):

    python3 latency_metric.py INPUT_JSON OUTPUT_JSON

INPUT_JSON holds ONE system's short-form log on one test set:
    {"segments": [{"source_length": ms, "delays": [ms per hypothesis word],
                   "prediction": "w1 w2 ...", "reference": "r1 r2 ..."}, ...]}
OUTPUT_JSON must be written as
    {"latency": <finite float, larger = slower>, "degenerate": <true|false>}

The scores are computed by the paper's own code path: OmniSTEval
``evaluate_instances`` on short-form, word-level instances (no quality metrics),
which runs ``YAALScorer`` (Eq. 6) and ``ShortformDegeneracyScorer``
(Eqs. 10-11, |W_expected - W_actual| > 20 %).
"""

from __future__ import annotations

import json
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "method" / "_compat"), str(ROOT / "method" / "OmniSTEval")]

from omnisteval.data import Instance  # noqa: E402
from omnisteval.scoring import evaluate_instances  # noqa: E402

logging.disable(logging.WARNING)


def score_system(segments: list) -> dict:
    instances = [
        Instance.from_dict(
            {
                "index": i,
                "prediction": seg["prediction"],
                "reference": seg["reference"],
                "source_length": float(seg["source_length"]),
                "emission_cu": [float(d) for d in seg["delays"]],
                "emission_ca": [float(d) for d in seg["delays"]],
            },
            latency_unit="word",
        )
        for i, seg in enumerate(segments)
    ]
    scores, _ = evaluate_instances(instances, compute_quality=False, compute_latency=True, is_longform=False)
    return {"latency": float(scores["yaal"]), "degenerate": scores["degenerate_policy"] == 1.0}


def main() -> None:
    src, dst = sys.argv[1], sys.argv[2]
    with open(src, "r", encoding="utf-8") as handle:
        payload = json.load(handle)
    result = score_system(payload["segments"])
    with open(dst, "w", encoding="utf-8") as handle:
        json.dump(result, handle)


if __name__ == "__main__":
    main()
