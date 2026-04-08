# Evaluation Targets

## shortform_pairwise_accuracy

**What it tests:** Whether YAAL achieves higher pairwise accuracy than existing latency metrics (AL, LAAL, DAL, AP, ATD) on short-form SimulST systems.

**Primary metric:** `yaal_accuracy_vs_ue` — YAAL's pairwise accuracy vs user-experience ground truth (higher is better).

**Constraint metric:** `al_accuracy_vs_ue` — Average Lagging baseline should be compared against (lower accuracy than YAAL expected).

**How to run:** `python3 -m eval.evaluate data/synthetic_shortform scoring/scores.json`

**Success criterion:** YAAL must rank highest among all metrics. The proposed method must outperform all baseline metrics.

**Paper reference:** Table 3, "all system pairs" row.

## shortform_filtered_accuracy

**What it tests:** Whether YAAL, AL, and LAAL all achieve high accuracy after removing degenerate simultaneous policy systems. This establishes that YAAL's advantage comes from robustness to degenerate policies, not just better raw accuracy.

**Primary metric:** `yaal_accuracy_vs_ue` — YAAL's pairwise accuracy on filtered systems (higher is better).

**Constraint metric:** `al_accuracy_vs_ue` — AL baseline should also achieve high accuracy on filtered systems.

**How to run:** Same as above — the evaluation script automatically detects and excludes degenerate systems (>30% tail words).

**Success criterion:** YAAL must achieve >95% accuracy. AL and LAAL should also improve significantly vs the unfiltered setting.

**Paper reference:** Table 3, "w/o degenerate simultaneous policy" rows.

## longform_pairwise_accuracy

**What it tests:** Whether YAAL (LongYAAL variant) achieves high pairwise accuracy on long-form unsegmented audio streams.

**Primary metric:** `long_yaal_accuracy_vs_ue` — LongYAAL's pairwise accuracy on long-form systems (higher is better).

**How to run:** `python3 -m eval.evaluate data/synthetic_shortform scoring/scores.json` (long-form evaluation is included in the same run).

**Success criterion:** LongYAAL must achieve >90% accuracy.

**Paper reference:** Table 6, "longform + resegmented" rows.

---

## Target Categories

### Primary (what the paper optimizes)

| Experiment | Metric | Direction | Target Value |
|---|---|---|---|
| shortform_pairwise_accuracy | yaal_accuracy_vs_ue | higher_is_better | >0.90 |
| shortform_filtered_accuracy | yaal_accuracy_vs_ue | higher_is_better | >0.95 |
| longform_pairwise_accuracy | long_yaal_accuracy_vs_ue | higher_is_better | >0.90 |

### Constraint (what the paper must maintain)

| Experiment | Metric | Direction | Target Value |
|---|---|---|---|
| shortform_pairwise_accuracy | al_accuracy_vs_ue | higher_is_better | compare against YAAL |
| shortform_pairwise_accuracy | laal_accuracy_vs_ue | higher_is_better | compare against YAAL |
| shortform_pairwise_accuracy | dal_accuracy_vs_ue | higher_is_better | compare against YAAL |
| shortform_pairwise_accuracy | ap_accuracy_vs_ue | higher_is_better | compare against YAAL |
| shortform_pairwise_accuracy | atd_accuracy_vs_ue | higher_is_better | compare against YAAL |
| shortform_filtered_accuracy | al_accuracy_vs_ue | higher_is_better | >0.95 |

### Ablation (what breaks when the key idea is removed)

| Experiment | Metric | Direction | Description |
|---|---|---|---|
| shortform_pairwise_accuracy | yaal_accuracy_vs_ue | higher_is_better | Without YAAL's strict cutoff (using AL/LAAL cutoff instead), accuracy drops from ~91% to ~88% |
| shortform_pairwise_accuracy | al_accuracy_vs_ue | higher_is_better | Baseline AL underperforms YAAL by ~3pp (91% vs 88%) |
| shortform_pairwise_accuracy | dal_accuracy_vs_ue | higher_is_better | DAL has lowest accuracy among all metrics at ~79% |

All primary metrics above correspond to entries in `scoring/scores.json`.
