# Evaluation Targets

## Primary Experiment: shortform_pairwise_accuracy

YAAL (Yet Another Average Lagging) achieves high pairwise accuracy vs user-experience ground truth on synthetic SimulST data. This is the main metric from the paper's Table 3.

- **Metric**: yaal_accuracy_vs_ue (higher is better)
- **Paper target**: ~0.98
- **Baseline target (AL)**: ~0.64
- **Baseline target (LAAL)**: ~0.67
- **Baseline target (AP)**: ~0.73
- **Baseline target (DAL)**: ~0.57
- **Baseline target (ATD)**: ~0.54

YAAL must rank highest among all metrics.

## Constraint Metric: accuracy_consistency

All metrics should maintain consistent accuracy across bootstrap samples. Target: 95% CI width < 0.20.

## Ablation: degenerate_policy_detection

A good latency metric should handle degenerate simultaneous policies where systems emit cheap prefixes but finish most translation offline. Test: after removing degenerate systems, all metrics should improve.

- Degenerate systems defined as: >30% of output words emitted after segment end
- After filtering, target accuracy for all metrics: >0.90
