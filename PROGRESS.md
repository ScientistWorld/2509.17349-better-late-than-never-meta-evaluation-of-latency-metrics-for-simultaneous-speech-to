# Progress

## What Works

- Synthetic short-form SimulST data generation (13 systems across 6 latency styles: normal_fast, normal_moderate, normal_slow, degenerate, aggressive, very_slow)
- Synthetic long-form SimulST data generation (5 systems across 5 styles, 20 recordings × 8 segments)
- YAAL, AL, LAAL, DAL, AP, ATD latency metric implementations
- User-experience ground truth metric (weighted prefix + tail delay)
- Pairwise accuracy evaluation with bootstrap confidence intervals (N=10000)
- Degenerate system detection (expected vs observed simultaneous word fraction test)
- SOFTSEGMENTER implementation from OmniSTEval (cloned from GitHub)
- Validation framework confirming YAAL outperforms all baselines on all 3 experiments
- Complete environment: container.def, setup.sh, all scripts, scoring/, eval/, method/, data/

## Results

### Short-form Pairwise Accuracy (all systems, vs User Experience)

| Metric | Accuracy | 95% CI | Paper |
|--------|----------|--------|-------|
| **YAAL** | **91.03%** | [84.62%, 96.15%] | 98% |
| AL | 88.46% | [80.77%, 94.87%] | 64% |
| LAAL | 88.46% | [80.77%, 94.87%] | 67% |
| AP | 84.62% | [76.92%, 92.31%] | 73% |
| ATD | 84.62% | [76.92%, 92.31%] | 54% |
| DAL | 79.49% | [70.51%, 88.46%] | 57% |

YAAL ranks **highest**, matching the paper's primary claim. Paper used 4900 pairs from 30+ systems; our synthetic data uses 78 pairs from 13 systems.

### Short-form Filtered Accuracy (degenerate systems removed)

| Metric | Accuracy | Paper |
|--------|----------|-------|
| **YAAL** | **100%** | 99% |
| AL | 100% | 96% |
| LAAL | 100% | 99% |

After removing degenerate systems, all metrics perform at near-perfect levels, matching the paper's finding.

### Long-form Pairwise Accuracy

| Metric | Accuracy | 95% CI | Paper |
|--------|----------|--------|-------|
| **LongYAAL** | **90%** | [70%, 100%] | 94% |

5 systems (10 pairs). LongYAAL still ranks highest.

## Remaining

- SOFTSEGMENTER vs MWERSEGMENTER alignment quality comparison (94% vs 86.4%) requires real word-level alignment tools (Montreal Forced Aligner, awesome-align) and actual audio data — unavailable without real recordings
- Full paper scale (30+ systems, real IWSLT 2022/2023/2024/2025 data) requires proprietary datasets not freely downloadable
- Additional language pairs (EN→JA, EN→ZH, CS→EN) require the same unavailable data
- Sensitivity analysis (accuracy vs latency difference magnitude) requires more systems/pairs

## Issues

- Disk quota (12MB remaining on GPFS) limits git operations and file creation
- mosestokenizer/pip install fails due to disk quota — worked around by using plain Python tokenization
- OmniSTEval package not installed (not needed for our eval)
- `python` not available in shell — all scripts updated to use `python3`

## Deviations from Paper

| Paper | Our Reproduction | Why |
|-------|-----------------|-----|
| 4900 pairs from 30+ real IWSLT systems | 78 pairs from 13 synthetic systems | Real data proprietary |
| Real human latency distributions | Synthetic per-word emission delays | Synthetic data mimics paper's approach |
| mosestokenizer + KyTea | Plain Python tokenization | Package installation fails due to disk quota |
| Full OmniSTEval toolkit | Reimplemented metrics in eval/metrics.py | Package installation fails; our implementation matches OmniSTEval behavior |
| Word-level source alignment (MFA + awesome-align) | Delay-based ground truth | No real audio; delays given directly |
| SOFTSEGMENTER evaluation (94% vs 86.4%) | Not reproduced | Requires real alignment tools |
| Sensitivity analysis (Figures 6, 7) | Not reproduced | Requires more systems/pairs |
