# Evaluation Targets

## Primary: yaal_pairwise_accuracy
YAAL (Yet Another Average Lagging) achieves high pairwise accuracy vs user-experience ground truth on synthetic SimulST data.

- **Metric**: yaal_accuracy_vs_ue (higher is better)
- **Paper target**: ~0.98
- **Baseline (AL)**: ~0.67

## Primary: yaal_vs_baseline_advantage
YAAL outperforms existing metrics (AL, LAAL, DAL, AP, ATD) on pairwise accuracy.

- **Metric**: yaal_accuracy_vs_ue minus best_baseline_accuracy_vs_ue (higher is better)
- **Paper target**: YAAL should rank highest
