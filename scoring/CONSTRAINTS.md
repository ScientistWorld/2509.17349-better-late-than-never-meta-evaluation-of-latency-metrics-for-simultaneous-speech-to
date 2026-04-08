# Scientist Constraints

These define what a scientist must hold fixed when trying to improve on this paper's results, so that improvement requires genuine methodology, not resource scaling.

## Dataset (MUST be fixed)

- **Short-form:** Use `data/synthetic_shortform/` — contains 13 systems across 6 latency styles (normal_fast, normal_moderate, normal_slow, degenerate, aggressive, very_slow). Each system has 100 segments with emission delays.
- **Long-form:** Use `data/synthetic_longform/` — contains 5 systems across 5 styles (normal, fast, slow, very_slow). Each system has 20 recordings × 8 segments.
- **No external datasets.** The scientist may not substitute other datasets.
- **No data augmentation or modification** of the existing data.

## Ground Truth (MUST be fixed)

- Use `user_experience` as the ground truth metric for pairwise accuracy comparisons.
- The ground truth metric is defined in `eval/metrics.py` (compute_user_experience function).
- Do NOT use a different ground truth metric without re-running all baseline comparisons.

## Evaluation Protocol (MUST be fixed)

- Use pairwise accuracy (sign agreement) as the evaluation metric, not raw correlation or MAE.
- Use bootstrap resampling (N=10000) for confidence intervals.
- Compare on the same system pairs as this paper — do not cherry-pick which pairs to evaluate.

## Metrics to Compare (MUST include)

When claiming improvement over this paper, the scientist must compare against at minimum:
- YAAL (the proposed metric)
- AL (Average Lagging)
- LAAL (Length-Adaptive Average Lagging)
- DAL (Differentiable Average Lagging)
- AP (Average Proportion)
- ATD (Average Token Delay)

All six metrics are implemented in `eval/metrics.py`.

## Compliance Checklist

- [ ] Using the provided synthetic dataset in `data/synthetic_shortform/` and `data/synthetic_longform/`
- [ ] Evaluation uses pairwise accuracy against `user_experience` ground truth
- [ ] Comparing all six latency metrics (YAAL, AL, LAAL, DAL, AP, ATD) on the same system pairs
- [ ] Bootstrap CI with N=10000
- [ ] No external data or models
