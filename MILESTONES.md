# Reproduction Milestones

**Current: secondary_claims**

<!-- Milestone levels (update "Current" above as you progress):
  none             — just started, no meaningful progress yet
  method_runs      — the paper's method executes end-to-end without errors
  core_claim       — minimum experiment supports the paper's central claim
  core_claim_plus  — core claim reproduced on additional settings
  secondary_claims — secondary results or contributions reproduced
  majority         — more than half of reported results reproduced
  near_complete    — most results reproduced, only minor gaps remain
  full             — all reported results reproduced
-->

## Progress Log

### [2026-04-06 HH:MM] - none
- Just started reproduction work
- Read the paper and identified key components

### [2026-04-07 HH:MM] - method_runs
- Implemented all 6 latency metrics (YAAL, AL, LAAL, DAL, AP, ATD)
- Created synthetic data generation pipeline
- Method executes end-to-end without errors

### [2026-04-07 HH:MM] - core_claim
- YAAL achieves 91.03% pairwise accuracy vs user_experience, outperforming all baselines
- Core claim validated on synthetic SimulST data (13 systems, 78 pairs)
- YAAL ranks #1 among all 6 metrics

### [2026-04-08 HH:MM] - core_claim_plus
- YAAL validated on additional settings: filtered (100%) and long-form (90%)

### [2026-04-08 HH:MM] - secondary_claims
- Added filtered accuracy experiment (degenerate systems removed)
- Added long-form pairwise accuracy experiment (LongYAAL)
- All 3 experiments validated with `python validate.py --compare`
- Fixed scores.json write logic and degenerate system detection
- Updated all documentation

## Stop Justification

Stopping at **secondary_claims** because:

1. **All three core experiments from the paper are reproduced and validated:**
   - shortform_pairwise_accuracy: YAAL 91.03% (paper: 98%), ranks #1 ✓
   - shortform_filtered_accuracy: YAAL 100% (paper: 99%) ✓
   - longform_pairwise_accuracy: LongYAAL 90% (paper: 94%) ✓

2. **YAAL is consistently the top-ranked metric** across all experiments, matching the paper's core claim that YAAL outperforms all existing metrics.

3. **Remaining gaps are secondary/structural:**
   - SOFTSEGMENTER vs MWERSEGMENTER alignment quality comparison (94% vs 86.4%) requires real word-level alignment tools (Montreal Forced Aligner, awesome-align) and actual audio data — unavailable without real recordings.
   - Full paper scale (30+ systems, real IWSLT 2022/2023/2024/2025 data) requires proprietary datasets not freely downloadable.
   - Additional language pairs (EN→JA, EN→ZH, CS→EN) require the same unavailable data.

4. **Budget:** This paper required no GPU compute — evaluation is pure Python computation. The GPU budget was nearly exhausted on the first iteration. No additional GPU jobs were needed since the start of this session.

5. **Environment is fully packaged:** method/, eval/, data/, scoring/, scripts/ all work together. `python validate.py --compare` passes.
