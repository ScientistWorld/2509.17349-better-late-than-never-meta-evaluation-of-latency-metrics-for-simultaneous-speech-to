# Evaluation Targets

## shortform_pairwise_accuracy

**What it tests:** Whether YAAL achieves higher pairwise accuracy than existing latency metrics (AL, LAAL, DAL, AP, ATD) on short-form SimulST systems.

**Primary metric:** `yaal_accuracy_vs_ue` — YAAL's pairwise accuracy vs user-experience ground truth (higher is better).

**How to run:** `python -m eval.evaluate data/synthetic_shortform scoring/scores.json`

**Success criterion:** YAAL must rank highest among all metrics. The proposed method must outperform all baseline metrics.

**Paper reference:** Table 3, "all system pairs" row.

## shortform_filtered_accuracy

**What it tests:** Whether YAAL, AL, and LAAL all achieve high accuracy after removing degenerate simultaneous policy systems. This establishes that YAAL's advantage comes from robustness to degenerate policies, not just better raw accuracy.

**Primary metric:** `yaal_accuracy_vs_ue` — YAAL's pairwise accuracy on filtered systems (higher is better).

**How to run:** Same as above — the evaluation script automatically detects and excludes degenerate systems (>30% tail words).

**Success criterion:** YAAL must achieve >95% accuracy. AL and LAAL should also improve significantly vs the unfiltered setting.

**Paper reference:** Table 3, "w/o degenerate simultaneous policy" rows.

## longform_pairwise_accuracy

**What it tests:** Whether YAAL (LongYAAL variant) achieves high pairwise accuracy on long-form unsegmented audio streams.

**Primary metric:** `long_yaal_accuracy_vs_ue` — LongYAAL's pairwise accuracy on long-form systems (higher is better).

**How to run:** `python -m eval.evaluate data/synthetic_shortform scoring/scores.json` (long-form evaluation is included in the same run).

**Success criterion:** LongYAAL must achieve >90% accuracy.

**Paper reference:** Table 6, "longform + resegmented" rows.

---

## All experiments

| Experiment | Primary Metric | Direction | Method |
|---|---|---|---|
| shortform_pairwise_accuracy | yaal_accuracy_vs_ue | higher_is_better | yaal |
| shortform_filtered_accuracy | yaal_accuracy_vs_ue | higher_is_better | yaal |
| longform_pairwise_accuracy | long_yaal_accuracy_vs_ue | higher_is_better | long_yaal |

All primary metrics above correspond to entries in `scoring/scores.json`.
