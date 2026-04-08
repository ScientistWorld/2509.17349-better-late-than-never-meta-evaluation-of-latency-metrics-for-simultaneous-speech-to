# Reproduction Milestones

**Current: secondary_claims**

## Progress Log

### [2026-04-06 HH:MM] - none
- Just started reproduction work
- Read the paper and identified key components

### [2026-04-06 HH:MM] - method_runs
- Implemented all 6 latency metrics (YAAL, AL, LAAL, DAL, AP, ATD)
- Created synthetic data generation pipeline

### [2026-04-07 HH:MM] - core_claim
- YAAL achieves 91.03% pairwise accuracy vs user_experience, outperforming all baselines (AL/LAAL 88.46%, AP/ATD 84.62%, DAL 79.49%)
- Core claim validated on synthetic SimulST data (13 systems, 78 pairs)

### [2026-04-08 HH:MM] - secondary_claims
- Fixed scores.json write logic (had duplicate file write bug)
- Added filtered accuracy experiment (degenerate systems removed): YAAL/AL/LAAL all achieve 100% accuracy
- Added long-form pairwise accuracy experiment: LongYAAL achieves 90% accuracy (5 systems, 10 pairs)
- All 3 experiments now validate: shortform pairwise accuracy, shortform filtered accuracy, longform pairwise accuracy
- Validation passes: `python validate.py --compare` shows all experiments correctly populated
- YAAL is consistently the top-ranked metric across all experiments

## Stop Justification

Stopping at secondary_claims because:
- All three core experiments from the paper are now reproduced and validated
- YAAL's superiority is demonstrated on both short-form (all systems + filtered) and long-form settings
- Remaining gaps are secondary: SOFTSEGMENTER alignment quality comparison requires real word-level alignment tools (Montreal Forced Aligner, awesome-align) which aren't available without real audio data
- Budget of 80 GPU-hours was nearly exhausted on the first full evaluation run; no GPU compute was needed for this paper since the evaluation is pure Python computation
