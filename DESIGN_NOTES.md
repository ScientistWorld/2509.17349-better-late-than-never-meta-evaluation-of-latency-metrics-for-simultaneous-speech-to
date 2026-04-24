# Design Notes — Iteration 6 (designer_stage_2)

## What was reviewed and changed

### Critical Gap Fixed: Longform Evaluation Missing from Train/Test Split

**Problem Found:** The original train/test split only evaluated `shortform_pairwise_accuracy` and `shortform_filtered_accuracy` experiments, but `longform_pairwise_accuracy` has 15% weight in `reference.json`. This meant 15% of the overall scoring was untested by the anti-shortcut split.

**Fix Applied:**
- Added `build_longform_benchmark()` and `evaluate_longform()` to both `eval/train/evaluate.py` and `eval/test/evaluate.py`
- Train longform: 5 systems (`train_lf_quick`, `train_lf_medium`, `train_lf_slow`, `train_lf_spill`, `train_lf_crossburst`), 10 recordings, seed 161803
- Test longform: 5 systems (`test_lf_quick`, `test_lf_medium`, `test_lf_slow`, `test_lf_spill`, `test_lf_crossburst`), 10 recordings, seed 141421
- Both include cross-segment spillover policies (`lf_spill`, `lf_crossburst`) to test YAAL's core claim about handling segment boundary cases

### All Metrics Now Have Descriptions

Added `description` field to every metric entry in `reference.json` that was missing one. This ensures future agents understand what each metric measures.

### Updated Longform Description

Changed `longform_pairwise_accuracy` description from "reference-only context" to indicate it is now covered by the train/test split.

## Design Principles Applied

### Split Style
- **Different synthetic data**: Different random seeds, different sentence pools, different jitter ranges
- Train seed: 314159 (shortform), 161803 (longform)
- Test seed: 271828 (shortform), 141421 (longform)
- Both slices have 64 shortform examples and 10 longform recordings
- System IDs and latency values differ between slices to prevent memorization

### Anti-Shortcut Measures
1. **Multiple metrics per experiment**: yaal/al/laal/dal/ap accuracy + constraint metrics
2. **Constraint metrics**: `latency_mae_ms` penalizes ranking-only shortcuts, `degenerate_policy_f1` checks diagnostic capability, `normal_policy_retention` catches overzealous filtering
3. **Different data distributions**: Slightly different jitter ranges, different source length distributions, different sentence pools
4. **Longform coverage**: Now tests YAAL's claim about cross-segment spillover handling

### Verified No Issues
- No leakage between train and test (grep confirms no cross-imports)
- No hardcoded method names in scripts
- Scripts reference correct modules (`eval.train.evaluate`, `eval.test.evaluate`)
- Scripts write to correct output files (`scores_train.json`, `scores_test.json`)
- No pre-existing score files present
- Syntax checks pass for both Python and Bash

## Runtime Concerns for Next Iteration

### Potential Performance Note
The train and test evaluators now run:
- 6 shortform systems × 64 examples each (via OmniSTEval CLI)
- 5 longform systems × 10 recordings each (via OmniSTEval CLI)

This is 6 shortform + 5 longform = 11 CLI invocations per slice. The OmniSTEval CLI is lightweight, but total runtime may be ~30-60 seconds per slice depending on hardware.

### Metric Saturation Risk
The `yaal_accuracy` metric tends toward 1.0 when:
1. The YAAL implementation is correct
2. Systems have well-separated latency values
3. The number of system pairs is small

With 6 shortform systems (15 pairs) and 5 longform systems (10 pairs), the pairwise accuracy is sensitive to individual ranking errors. A method that gets 14/15 correct on shortform scores 0.9333, which is visible. This is healthy for the gym.

### Longform Experiment Weight
The `longform_pairwise_accuracy` experiment has weight 0.15 (15%). With 5 systems, there are only 10 pairwise comparisons, making it sensitive but potentially noisier than shortform. The weight seems appropriate given this sensitivity.

## Summary
The train/test split now covers all three experiments with appropriate anti-shortcut measures:
- `shortform_pairwise_accuracy` (75%): Tests YAAL on boundary-exploiting policies
- `shortform_filtered_accuracy` (10%): Tests YAAL on non-degenerate systems
- `longform_pairwise_accuracy` (15%): Tests YAAL on multi-segment recordings with cross-segment spillover

The split uses different synthetic data with different seeds, sentence pools, and jitter parameters to prevent memorization while maintaining calibrated difficulty.
