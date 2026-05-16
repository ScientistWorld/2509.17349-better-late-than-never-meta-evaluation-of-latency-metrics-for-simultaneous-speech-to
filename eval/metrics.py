#!/usr/bin/env python3
"""Utility metrics for the OmniSTEval wrapper evaluation."""

from __future__ import annotations

from itertools import combinations
from typing import Dict


def pairwise_accuracy(values: Dict[str, float], reference: Dict[str, float], min_reference_gap_ms: float = 0.0) -> float:
    """Return ranking accuracy for one metric against the reference latency."""
    comparisons = 0
    correct = 0
    for left, right in combinations(sorted(reference), 2):
        delta_ref = reference[left] - reference[right]
        delta_val = values[left] - values[right]
        if abs(delta_ref) < min_reference_gap_ms:
            delta_ref = 0.0
        comparisons += 1
        if (delta_ref > 0 and delta_val > 0) or (delta_ref < 0 and delta_val < 0) or (delta_ref == 0 and delta_val == 0):
            correct += 1
    return correct / comparisons if comparisons else 0.0


def latency_mae(values: Dict[str, float], reference: Dict[str, float]) -> float:
    """Return mean absolute error against the exact latency reference."""
    shared = [key for key in sorted(reference) if key in values]
    if not shared:
        return 0.0
    return sum(abs(values[key] - reference[key]) for key in shared) / len(shared)


def degenerate_f1(predicted: Dict[str, bool], reference: Dict[str, bool]) -> float:
    """Return F1 for predicted degenerate-policy labels."""
    tp = sum(1 for key, value in reference.items() if value and predicted.get(key, False))
    fp = sum(1 for key, value in reference.items() if not value and predicted.get(key, False))
    fn = sum(1 for key, value in reference.items() if value and not predicted.get(key, False))
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    return 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0


def normal_retention(predicted_degenerate: Dict[str, bool], reference_degenerate: Dict[str, bool]) -> float:
    """Return the fraction of normal systems retained after filtering."""
    normal = [key for key, value in reference_degenerate.items() if not value]
    if not normal:
        return 0.0
    retained = sum(1 for key in normal if not predicted_degenerate.get(key, False))
    return retained / len(normal)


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
