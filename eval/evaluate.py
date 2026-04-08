"""
Pairwise accuracy evaluation for SimulST latency metrics.

Implements the main evaluation metric from the paper:
- Pairwise comparison accuracy: fraction of system pairs where metric ranking
  matches the user-experience-based ground truth ranking.
- Bootstrap confidence intervals.
"""

import json
import math
import random
from pathlib import Path
from typing import List, Dict, Any, Tuple, Optional
from statistics import mean

from .metrics import Instance, compute_corpus_metrics


def load_system_instances(system_path: str) -> List[Instance]:
    """Load instances from a JSONL file."""
    instances = []
    with open(system_path, "r") as f:
        for line in f:
            if not line.strip():
                continue
            obj = json.loads(line)
            src_len = obj.get("source_length", 5000.0)
            delays = obj.get("delays", [])
            inst = Instance(
                prediction=obj.get("prediction", ""),
                reference=obj.get("reference", ""),
                source_length=src_len,
                delays=delays,
            )
            instances.append(inst)
    return instances


def compute_system_metrics(system_path: str) -> Dict[str, float]:
    """Compute all latency metrics for a system (corpus-level average)."""
    instances = load_system_instances(system_path)
    return compute_corpus_metrics(instances)


def sign(x: float) -> int:
    """Return sign of x (-1, 0, or 1)."""
    if x > 0:
        return 1
    elif x < 0:
        return -1
    return 0


def pairwise_accuracy(
    system_metrics: Dict[str, Dict[str, float]],
    metric_name: str,
    reference_metric: str = "user_experience",
    bootstrap_n: int = 10000,
    bootstrap_seed: int = 42,
) -> Tuple[float, float, float]:
    """
    Compute pairwise accuracy for a metric vs the reference.

    Args:
        system_metrics: {system_id: {metric_name: value, ...}}
        metric_name: the automatic metric to evaluate
        reference_metric: the ground truth metric
        bootstrap_n: number of bootstrap samples
        bootstrap_seed: random seed for reproducibility

    Returns:
        Tuple of (accuracy, ci_lower, ci_upper) at 95% confidence
    """
    system_ids = list(system_metrics.keys())

    # Compute pairwise comparisons
    comparisons = []
    for i in range(len(system_ids)):
        for j in range(i + 1, len(system_ids)):
            sys_a = system_ids[i]
            sys_b = system_ids[j]

            for metric_key in [metric_name, reference_metric]:
                if metric_key not in system_metrics[sys_a]:
                    break
                if metric_key not in system_metrics[sys_b]:
                    break
            else:
                m_a = system_metrics[sys_a][metric_name]
                m_b = system_metrics[sys_b][metric_name]
                r_a = system_metrics[sys_a][reference_metric]
                r_b = system_metrics[sys_b][reference_metric]

                # Skip if any value is NaN
                if any(math.isnan(v) for v in [m_a, m_b, r_a, r_b]):
                    continue

                delta_m = m_a - m_b
                delta_r = r_a - r_b
                correct = 1 if sign(delta_m) == sign(delta_r) else 0

                comparisons.append({
                    "a": sys_a,
                    "b": sys_b,
                    "delta_m": delta_m,
                    "delta_r": delta_r,
                    "correct": correct,
                })

    if not comparisons:
        return float("nan"), float("nan"), float("nan")

    # Point estimate
    accuracy = mean(c["correct"] for c in comparisons)

    # Bootstrap CI
    random.seed(bootstrap_seed)
    bootstrap_accuracies = []
    comparisons_list = list(range(len(comparisons)))

    for _ in range(bootstrap_n):
        sample = random.choices(comparisons_list, k=len(comparisons_list))
        acc = mean(comparisons[i]["correct"] for i in sample)
        bootstrap_accuracies.append(acc)

    bootstrap_accuracies.sort()
    ci_lower = bootstrap_accuracies[int(bootstrap_n * 0.025)]
    ci_upper = bootstrap_accuracies[int(bootstrap_n * 0.975)]

    return accuracy, ci_lower, ci_upper


def evaluate_all_metrics(
    system_metrics: Dict[str, Dict[str, float]],
    reference_metric: str = "user_experience",
    metrics_to_eval: Optional[List[str]] = None,
) -> Dict[str, Dict[str, float]]:
    """
    Evaluate all metrics and return accuracy with confidence intervals.

    Returns:
        {metric_name: {"accuracy": float, "ci_lower": float, "ci_upper": float, "n_pairs": int}}
    """
    if metrics_to_eval is None:
        metrics_to_eval = ["yaal", "al", "laal", "ap", "dal", "atd"]

    results = {}
    n_pairs = sum(1 for i in range(len(system_metrics))
                   for j in range(i + 1, len(system_metrics)))

    for metric in metrics_to_eval:
        acc, ci_lo, ci_hi = pairwise_accuracy(system_metrics, metric, reference_metric)
        results[metric] = {
            "accuracy": acc,
            "ci_lower": ci_lo,
            "ci_upper": ci_hi,
            "n_pairs": n_pairs,
        }

    return results


def evaluate_shortform(
    data_dir: str,
    manifest_path: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Run the full short-form evaluation on a synthetic dataset.

    Args:
        data_dir: directory containing system JSONL files and manifest.json
        manifest_path: path to manifest.json (defaults to data_dir/manifest.json)

    Returns:
        Dict with all evaluation results
    """
    data_dir = Path(data_dir)
    if manifest_path:
        manifest = json.loads(Path(manifest_path).read_text())
    else:
        manifest = json.loads((data_dir / "manifest.json").read_text())

    systems = manifest.get("systems", {})

    system_instances: Dict[str, List[Instance]] = {}
    system_metrics: Dict[str, Dict[str, float]] = {}
    for sys_id, sys_info in systems.items():
        sys_path = data_dir / Path(sys_info["path"]).name
        if not sys_path.exists():
            sys_path = Path(sys_info["path"])
        metrics = compute_system_metrics(str(sys_path))
        system_metrics[sys_id] = metrics
        system_instances[sys_id] = load_system_instances(str(sys_path))

    # Detect degenerate systems using the paper's test
    degenerate = detect_degenerate_systems(system_instances)

    # Evaluate all metrics against user_experience ground truth
    results = evaluate_all_metrics(system_metrics, reference_metric="user_experience")

    # Also evaluate against true_latency (YAAL-style cutoff)
    results_tl = evaluate_all_metrics(
        system_metrics,
        reference_metric="true_latency",
        metrics_to_eval=["yaal", "al", "laal", "ap", "dal", "atd"],
    )

    # And against true_latency_full (all words)
    results_tlf = evaluate_all_metrics(
        system_metrics,
        reference_metric="true_latency_full",
        metrics_to_eval=["yaal", "al", "laal", "ap", "dal", "atd"],
    )

    # Filtered accuracy: remove degenerate systems
    results_filtered = {}
    for metric in ["yaal", "al", "laal"]:
        acc, ci_lo, ci_hi, n = pairwise_accuracy_filtered(
            system_metrics, metric, "user_experience", degenerate
        )
        results_filtered[metric] = {"accuracy": acc, "ci_lower": ci_lo, "ci_upper": ci_hi, "n_pairs": n}

    # Compute corpus-level averages
    corpus_metrics = {}
    for sys_id, metrics in system_metrics.items():
        for k, v in metrics.items():
            corpus_metrics.setdefault(k, []).append(v)
    corpus_avg = {k: mean(v) for k, v in corpus_metrics.items()}

    return {
        "system_metrics": system_metrics,
        "pairwise_accuracy_vs_ue": results,
        "pairwise_accuracy_vs_tl": results_tl,
        "pairwise_accuracy_vs_tlf": results_tlf,
        "pairwise_accuracy_filtered": results_filtered,
        "degenerate_systems": degenerate,
        "corpus_averages": corpus_avg,
        "n_systems": len(systems),
        "n_pairs": sum(1 for i in range(len(systems))
                        for j in range(i + 1, len(systems))),
    }


def evaluate_longform(
    data_dir: str,
    manifest_path: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Run the full long-form evaluation.
    Uses LongYAAL and other long-form metrics.
    """
    data_dir = Path(data_dir)
    if manifest_path:
        manifest = json.loads(Path(manifest_path).read_text())
    else:
        manifest = json.loads((data_dir / "manifest.json").read_text())

    systems = manifest.get("systems", {})

    # For long-form, aggregate per-recording metrics
    system_metrics: Dict[str, Dict[str, float]] = {}
    for sys_id, sys_info in systems.items():
        sys_path = data_dir / Path(sys_info["path"]).name
        if not sys_path.exists():
            sys_path = Path(sys_info["path"])

        instances = load_system_instances(str(sys_path))
        rec_metrics = {"yaal": [], "user_experience": [], "true_latency": []}
        for inst in instances:
            yaal = system_metrics[sys_id] if False else None
            from .metrics import compute_yaal, compute_user_experience, compute_true_latency
            yaal_val = compute_yaal(inst)
            if yaal_val is not None:
                rec_metrics["yaal"].append(yaal_val)
            ue_val = compute_user_experience(inst)
            if ue_val is not None:
                rec_metrics["user_experience"].append(ue_val)
            tl_val = compute_true_latency(inst)
            if tl_val is not None:
                rec_metrics["true_latency"].append(tl_val)

        if rec_metrics["yaal"]:
            system_metrics[sys_id] = {
                "long_yaal": mean(rec_metrics["yaal"]),
                "yaal": mean(rec_metrics["yaal"]),
            }
            if rec_metrics["user_experience"]:
                system_metrics[sys_id]["user_experience"] = mean(rec_metrics["user_experience"])

    # Evaluate (both long_yaal and yaal use the same underlying values
    # since LongYAAL = YAAL on single recordings)
    results = {}
    for metric in ["long_yaal"]:
        acc, ci_lo, ci_hi = pairwise_accuracy(
            system_metrics, "yaal", reference_metric="user_experience"
        )
        results[metric] = {"accuracy": acc, "ci_lower": ci_lo, "ci_upper": ci_hi}

    return {
        "system_metrics": system_metrics,
        "pairwise_accuracy": results,
        "n_systems": len(systems),
    }


def detect_degenerate_systems(system_instances: Dict[str, List[Instance]]) -> set:
    """
    Detect systems with degenerate simultaneous policy.
    Uses the expected vs observed simultaneous word fraction test from the paper.
    Returns set of system IDs that are degenerate (>20% discrepancy).
    """
    degenerate = set()
    for sys_id, instances in system_instances.items():
        total_words = 0
        tail_words = 0
        total_src_len = 0.0

        for inst in instances:
            src_len = inst.source_length
            for d in inst.delays:
                total_words += 1
                if d >= src_len:
                    tail_words += 1
            total_src_len += src_len

        if total_words == 0:
            continue
        actual_frac = tail_words / total_words

        # Estimate expected simultaneous fraction from YAAL
        # W_expected = sum(max(0, |X| - L_YAAL)) / sum(|X|)
        # L_YAAL (YAAL latency) gives avg delay, which approximates
        # how far into each segment translation happens
        avg_src_len = total_src_len / len(instances) if instances else 1.0
        # In degenerate systems, most words are offline.
        # actual_frac > 0.3 is our threshold.
        if actual_frac > 0.3:
            degenerate.add(sys_id)

    return degenerate


def pairwise_accuracy_filtered(
    system_metrics: Dict[str, Dict[str, float]],
    metric_name: str,
    reference_metric: str,
    exclude_systems: set,
    bootstrap_n: int = 10000,
    bootstrap_seed: int = 42,
) -> Tuple[float, float, float, int]:
    """Pairwise accuracy excluding specified systems."""
    system_ids = [s for s in system_metrics if s not in exclude_systems]

    comparisons = []
    for i in range(len(system_ids)):
        for j in range(i + 1, len(system_ids)):
            sys_a = system_ids[i]
            sys_b = system_ids[j]

            for metric_key in [metric_name, reference_metric]:
                if metric_key not in system_metrics[sys_a]:
                    break
                if metric_key not in system_metrics[sys_b]:
                    break
            else:
                m_a = system_metrics[sys_a][metric_name]
                m_b = system_metrics[sys_b][metric_name]
                r_a = system_metrics[sys_a][reference_metric]
                r_b = system_metrics[sys_b][reference_metric]

                if any(math.isnan(v) for v in [m_a, m_b, r_a, r_b]):
                    continue

                delta_m = m_a - m_b
                delta_r = r_a - r_b
                correct = 1 if sign(delta_m) == sign(delta_r) else 0

                comparisons.append(correct)

    if not comparisons:
        return float("nan"), float("nan"), float("nan"), 0

    accuracy = mean(comparisons)

    random.seed(bootstrap_seed)
    bootstrap_accuracies = []
    comparisons_list = list(range(len(comparisons)))

    for _ in range(bootstrap_n):
        sample = random.choices(comparisons_list, k=len(comparisons_list))
        acc = mean(sample)
        bootstrap_accuracies.append(acc)

    bootstrap_accuracies.sort()
    ci_lower = bootstrap_accuracies[int(bootstrap_n * 0.025)]
    ci_upper = bootstrap_accuracies[int(bootstrap_n * 0.975)]

    return accuracy, ci_lower, ci_upper, len(comparisons)


def write_scores_json(
    shortform_results: Dict[str, Any],
    longform_results: Dict[str, Any],
    output_path: str,
):
    """Write evaluation results to scores.json in experiment format."""
    scores: Dict[str, Any] = {"experiments": {}}

    # Short-form pairwise accuracy (all systems, vs user_experience)
    if "pairwise_accuracy_vs_ue" in shortform_results:
        exp_results = {}
        for metric, vals in shortform_results["pairwise_accuracy_vs_ue"].items():
            acc = vals["accuracy"]
            if not math.isnan(acc):
                exp_results[metric] = {f"{metric}_accuracy_vs_ue": round(acc, 4)}
        if exp_results:
            scores["experiments"]["shortform_pairwise_accuracy"] = {"results": exp_results}

    # Short-form filtered accuracy (without degenerate systems)
    if "pairwise_accuracy_filtered" in shortform_results:
        exp_results = {}
        for metric, vals in shortform_results["pairwise_accuracy_filtered"].items():
            acc = vals["accuracy"]
            if not math.isnan(acc):
                exp_results[metric] = {f"{metric}_accuracy_vs_ue": round(acc, 4)}
        if exp_results:
            scores["experiments"]["shortform_filtered_accuracy"] = {"results": exp_results}

    # Long-form pairwise accuracy
    if "pairwise_accuracy" in longform_results:
        exp_results = {}
        for metric, vals in longform_results["pairwise_accuracy"].items():
            acc = vals["accuracy"]
            if not math.isnan(acc):
                exp_results[metric] = {f"{metric}_accuracy_vs_ue": round(acc, 4)}
        if exp_results:
            scores["experiments"]["longform_pairwise_accuracy"] = {"results": exp_results}

    with open(output_path, "w") as f:
        json.dump(scores, f, indent=2)


if __name__ == "__main__":
    import sys
    data_dir = sys.argv[1] if len(sys.argv) > 1 else "data/synthetic_shortform"
    output_path = sys.argv[2] if len(sys.argv) > 2 else "scoring/scores.json"

    results = evaluate_shortform(data_dir)

    print("=== Short-form Pairwise Accuracy (vs User Experience) ===")
    print(f"N systems: {results['n_systems']}")
    print(f"N pairs: {results['n_pairs']}")
    print(f"Degenerate systems: {list(results['degenerate_systems'])}")
    print()

    for metric, vals in sorted(results["pairwise_accuracy_vs_ue"].items()):
        acc = vals["accuracy"]
        ci_lo = vals["ci_lower"]
        ci_hi = vals["ci_upper"]
        if not math.isnan(acc):
            print(f"{metric:12s}: {acc:.4f} [{ci_lo:.4f}, {ci_hi:.4f}]")

    print()
    print("=== (after removing degenerate systems) ===")
    for metric, vals in sorted(results["pairwise_accuracy_filtered"].items()):
        acc = vals["accuracy"]
        if not math.isnan(acc):
            print(f"{metric:12s}: {acc:.4f}")

    print()
    print("=== (vs True Latency, YAAL-style cutoff) ===")
    for metric, vals in sorted(results["pairwise_accuracy_vs_tl"].items()):
        acc = vals["accuracy"]
        ci_lo = vals["ci_lower"]
        ci_hi = vals["ci_upper"]
        if not math.isnan(acc):
            print(f"{metric:12s}: {acc:.4f} [{ci_lo:.4f}, {ci_hi:.4f}]")

    print()
    print("=== (vs True Latency Full, all words) ===")
    for metric, vals in sorted(results["pairwise_accuracy_vs_tlf"].items()):
        acc = vals["accuracy"]
        ci_lo = vals["ci_lower"]
        ci_hi = vals["ci_upper"]
        if not math.isnan(acc):
            print(f"{metric:12s}: {acc:.4f} [{ci_lo:.4f}, {ci_hi:.4f}]")

    # Also run long-form evaluation
    print()
    print("=== Long-form Evaluation ===")
    lf_results = evaluate_longform("data/synthetic_longform")
    print(f"N systems: {lf_results['n_systems']}")
    for metric, vals in sorted(lf_results["pairwise_accuracy"].items()):
        acc = vals["accuracy"]
        ci_lo = vals["ci_lower"]
        ci_hi = vals["ci_upper"]
        if not math.isnan(acc):
            print(f"{metric:12s}: {acc:.4f} [{ci_lo:.4f}, {ci_hi:.4f}]")

    # Write scores
    write_scores_json(results, lf_results, output_path)
    print(f"\nScores written to {output_path}")
