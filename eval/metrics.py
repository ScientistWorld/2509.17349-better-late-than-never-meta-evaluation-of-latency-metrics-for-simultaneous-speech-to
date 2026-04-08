#!/usr/bin/env python3
"""Utility metrics for the OmniSTEval wrapper evaluation."""

from __future__ import annotations

from itertools import combinations
from typing import Dict, Iterable, List, Tuple


def pairwise_accuracy(values: Dict[str, float], reference: Dict[str, float]) -> float:
    """Return ranking accuracy for one metric against the reference latency."""
    comparisons = 0
    correct = 0
    for left, right in combinations(sorted(reference), 2):
        delta_ref = reference[left] - reference[right]
        delta_val = values[left] - values[right]
        comparisons += 1
        if (delta_ref > 0 and delta_val > 0) or (delta_ref < 0 and delta_val < 0) or (delta_ref == 0 and delta_val == 0):
            correct += 1
    return correct / comparisons if comparisons else 0.0


def parse_scores_tsv(path: str) -> Dict[str, float | str]:
    """Parse OmniSTEval's TSV output into a normalized dictionary."""
    key_map = {
        "BLEU": "bleu",
        "chrF": "chrf",
        "YAAL (CU)": "yaal",
        "AL (CU)": "al",
        "LAAL (CU)": "laal",
        "AP (CU)": "ap",
        "DAL (CU)": "dal",
        "YAAL (CA)": "ca_yaal",
        "AL (CA)": "ca_al",
        "LAAL (CA)": "ca_laal",
        "AP (CA)": "ca_ap",
        "DAL (CA)": "ca_dal",
        "LongYAAL (CU)": "long_yaal",
        "LongAL (CU)": "long_al",
        "LongLAAL (CU)": "long_laal",
        "LongAP (CU)": "long_ap",
        "LongDAL (CU)": "long_dal",
        "LongYAAL (CA)": "ca_long_yaal",
        "LongAL (CA)": "ca_long_al",
        "LongLAAL (CA)": "ca_long_laal",
        "LongAP (CA)": "ca_long_ap",
        "LongDAL (CA)": "ca_long_dal",
        "Simultaneous Words Fraction (%)": "swf",
        "Expected Simul. Words Fraction (%)": "efsw",
        "Degeneracy Test Value": "dsptv",
        "Likely Degenerate Simultaneous Policy": "degenerate_policy",
    }
    parsed: Dict[str, float | str] = {}
    with open(path, "r", encoding="utf-8") as handle:
        next(handle)
        for raw_line in handle:
            line = raw_line.rstrip("\n")
            if not line:
                continue
            name, value = line.split("\t", 1)
            key = key_map.get(name, name.lower().replace(" ", "_"))
            if value in {"YES", "NO"}:
                parsed[key] = value
            else:
                parsed[key] = float(value)
    return parsed
