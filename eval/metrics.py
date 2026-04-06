"""
Latency metrics for SimulST evaluation.

Implements all the metrics referenced in the paper:
- AP: Average Proportion
- AL: Average Lagging
- LAAL: Length-Adaptive Average Lagging
- DAL: Differentiable Average Lagging
- ATD: Average Token Delay
- YAAL: Yet Another Average Lagging
- LongYAAL: Long-form YAAL
"""

import math
from typing import List, Optional, Dict, Any
from dataclasses import dataclass


@dataclass
class Instance:
    """Represents one segment with emission timestamps and metadata."""
    prediction: str
    reference: str
    source_length: float  # ms
    delays: List[float]   # emission timestamps in ms
    source_words: Optional[int] = None


def tokenize(text: str) -> List[str]:
    return text.strip().split()


def compute_yaal(instance: Instance) -> Optional[float]:
    """
    Compute YAAL (Yet Another Average Lagging) for one instance.

    Key difference from LAAL: uses tau_YAAL = max{i | d_i < |X|}
    (strictly before segment end), avoiding tail word distortion.
    """
    delays = instance.delays
    source_length = instance.source_length

    if not delays or source_length <= 0:
        return None
    if delays[0] >= source_length:
        return None

    gamma = len(delays) / source_length if source_length > 0 else 1 / source_length
    yaal = 0.0
    tau = 0

    for t_minus_1, d in enumerate(delays):
        # YAAL cutoff: strictly before source_length
        if d >= source_length:
            break
        yaal += d - t_minus_1 / gamma
        tau = t_minus_1 + 1

    return yaal / tau if tau > 0 else None


def compute_yaal_longform(instance: Instance, time_to_recording_end: float) -> Optional[float]:
    """
    Compute LongYAAL for one instance in long-form regime.
    Includes all words before recording ends (not just before segment ends).
    """
    delays = instance.delays
    source_length = instance.source_length
    recording_end = time_to_recording_end

    if not delays or source_length <= 0:
        return None
    if delays[0] >= recording_end:
        return None

    gamma = len(delays) / source_length if source_length > 0 else 1 / source_length
    yaal = 0.0
    tau = 0

    for t_minus_1, d in enumerate(delays):
        if d >= recording_end:
            break
        yaal += d - t_minus_1 / gamma
        tau = t_minus_1 + 1

    return yaal / tau if tau > 0 else None


def compute_al(instance: Instance) -> Optional[float]:
    """
    Compute Average Lagging (AL) for one instance.
    Uses tau = min{i | d_i >= |X|} (first word at or after segment end).
    """
    delays = instance.delays
    source_length = instance.source_length

    if not delays or source_length <= 0:
        return None
    if delays[0] > source_length:
        return delays[0]

    gamma = len(delays) / source_length if source_length > 0 else 1 / source_length
    al = 0.0
    tau = 0

    for t_minus_1, d in enumerate(delays):
        al += d - t_minus_1 / gamma
        tau = t_minus_1 + 1
        if d >= source_length:
            break

    return al / tau if tau > 0 else None


def compute_laal(instance: Instance) -> Optional[float]:
    """
    Compute Length-Adaptive Average Lagging (LAAL) for one instance.
    Uses max(len(delays), |Y_ref|) for gamma instead of just |Y_ref|.
    """
    delays = instance.delays
    source_length = instance.source_length
    ref_len = len(tokenize(instance.reference)) if instance.reference else len(delays)

    if not delays or source_length <= 0:
        return None
    if delays[0] > source_length:
        return delays[0]

    gamma = max(len(delays), ref_len) / source_length
    laal = 0.0
    tau = 0

    for t_minus_1, d in enumerate(delays):
        laal += d - t_minus_1 / gamma
        tau = t_minus_1 + 1
        if d >= source_length:
            break

    return laal / tau if tau > 0 else None


def compute_ap(instance: Instance) -> Optional[float]:
    """
    Compute Average Proportion (AP) for one instance.
    AP = (1/|X|/|Y|) * sum_i d_i
    """
    delays = instance.delays
    source_length = instance.source_length
    tgt_len = len(delays)

    if not delays or source_length <= 0 or tgt_len == 0:
        return None

    return sum(delays) / (source_length * tgt_len)


def compute_dal(instance: Instance) -> Optional[float]:
    """
    Compute Differentiable Average Lagging (DAL) for one instance.
    Applies minimal delay constraint: d'_i = max(d_i, d'_{i-1} + 1/gamma)
    """
    delays = instance.delays
    source_length = instance.source_length
    target_length = len(delays)

    if not delays or source_length <= 0 or target_length == 0:
        return None

    gamma = target_length / source_length
    g_prime_last = 0.0
    dal = 0.0

    for i_minus_1, g in enumerate(delays):
        if i_minus_1 + 1 == 1:
            g_prime = g
        else:
            g_prime = max(g, g_prime_last + 1 / gamma)
        dal += g_prime - i_minus_1 / gamma
        g_prime_last = g_prime

    dal /= target_length
    return dal


def compute_atd(instance: Instance) -> Optional[float]:
    """
    Compute Average Token Delay (ATD) for one instance.
    Uses fixed 300ms per source token.
    """
    delays = instance.delays
    source_length = instance.source_length
    src_tokens = source_length / 300.0  # 300ms per token
    tgt_len = len(delays)

    if not delays or source_length <= 0 or tgt_len == 0 or src_tokens == 0:
        return None

    gamma = tgt_len / src_tokens
    atd = 0.0
    max_src_token_idx = src_tokens - 1

    for t, d in enumerate(delays):
        s_t = t - max(0, tgt_len - src_tokens)
        a_t = min(max(s_t, 0), max_src_token_idx)
        src_token_end = (a_t + 1) * 300
        atd += d - src_token_end

    return atd / tgt_len


def compute_user_experience(instance: Instance) -> Optional[float]:
    """
    Compute user-experience-based ground truth latency.

    This metric captures the actual user experience of waiting for translations.
    For words emitted during simultaneous mode (before source ends): full delay cost.
    For words emitted after source ends (tail): average delay cost (normalized).

    This represents a weighted user experience where:
    - Getting prefix words early is valuable
    - Offline tail translations still provide value, just less urgently
    """
    delays = instance.delays
    source_length = instance.source_length

    if not delays or source_length <= 0:
        return None

    prefix_delays = [d for d in delays if d < source_length]
    tail_delays = [d for d in delays if d >= source_length]

    if not prefix_delays and not tail_delays:
        return None

    # Prefix words: average emission delay
    prefix_cost = sum(prefix_delays) / len(prefix_delays) if prefix_delays else 0.0

    # Tail words: how late they are (after source end), capped
    tail_cost = 0.0
    if tail_delays:
        tail_lateness = [d - source_length for d in tail_delays]
        tail_cost = sum(tail_lateness) / len(tail_lateness)

    # User experience: weighted combination
    # More weight on prefix (getting info while listening is more valuable)
    # Some cost for tail lateness (still waiting)
    n_prefix = len(prefix_delays)
    n_tail = len(tail_delays)
    n_total = len(delays)

    if n_total == 0:
        return None

    # Weight: prefix words count 1.0 each, tail words count 0.3 each
    # This reflects that tail words provide less time-sensitive value
    ue_score = 0.0
    if n_prefix > 0:
        ue_score += sum(prefix_delays) / n_prefix
    if n_tail > 0:
        # Tail contribution: average lateness of tail words
        tail_lateness = sum(d - source_length for d in tail_delays) / n_tail
        # Scale by tail ratio
        ue_score += tail_lateness * (n_tail / n_total) * 1.5

    return ue_score


def compute_true_latency(instance: Instance) -> Optional[float]:
    """
    Compute ground truth latency (approximating paper's true latency).

    Uses YAAL-style cutoff: only words emitted strictly before segment end.
    This approximates the paper's true latency definition.
    """
    delays = instance.delays
    source_length = instance.source_length

    if not delays or source_length <= 0:
        return None
    if delays[0] >= source_length:
        return None

    gamma = len(delays) / source_length if source_length > 0 else 1 / source_length
    tl = 0.0
    tau = 0

    for t_minus_1, d in enumerate(delays):
        if d >= source_length:
            break
        ideal_d = t_minus_1 / gamma
        tl += d - ideal_d
        tau = t_minus_1 + 1

    return tl / tau if tau > 0 else None


def compute_true_latency_full(instance: Instance) -> Optional[float]:
    """
    True latency without cutoff - average delay over ALL words.
    Uses ideal policy as reference.
    """
    delays = instance.delays
    source_length = instance.source_length
    target_length = len(delays)

    if not delays or source_length <= 0 or target_length == 0:
        return None

    gamma = target_length / source_length
    tl = 0.0

    for t_minus_1, d in enumerate(delays):
        ideal_d = t_minus_1 / gamma
        tl += d - ideal_d

    return tl / target_length


def compute_all_metrics(instance: Instance, time_to_recording_end: Optional[float] = None) -> Dict[str, float]:
    """Compute all latency metrics for one instance."""
    metrics = {}

    yaal = compute_yaal(instance)
    if yaal is not None:
        metrics["yaal"] = yaal

    al = compute_al(instance)
    if al is not None:
        metrics["al"] = al

    laal = compute_laal(instance)
    if laal is not None:
        metrics["laal"] = laal

    ap = compute_ap(instance)
    if ap is not None:
        metrics["ap"] = ap

    dal = compute_dal(instance)
    if dal is not None:
        metrics["dal"] = dal

    atd = compute_atd(instance)
    if atd is not None:
        metrics["atd"] = atd

    tl = compute_true_latency(instance)
    if tl is not None:
        metrics["true_latency"] = tl

    tl_full = compute_true_latency_full(instance)
    if tl_full is not None:
        metrics["true_latency_full"] = tl_full

    ue = compute_user_experience(instance)
    if ue is not None:
        metrics["user_experience"] = ue

    if time_to_recording_end is not None:
        yaal_lf = compute_yaal_longform(instance, time_to_recording_end)
        if yaal_lf is not None:
            metrics["long_yaal"] = yaal_lf

    return metrics


def compute_corpus_metrics(instances: List[Instance], time_to_recording_end: Optional[float] = None) -> Dict[str, float]:
    """Compute corpus-level average metrics over all instances."""
    from statistics import mean

    all_metrics: Dict[str, List[float]] = {}
    for inst in instances:
        m = compute_all_metrics(inst, time_to_recording_end)
        for k, v in m.items():
            if not math.isnan(v):
                all_metrics.setdefault(k, []).append(v)

    result = {}
    for k, vals in all_metrics.items():
        if vals:
            result[k] = mean(vals)
    return result
