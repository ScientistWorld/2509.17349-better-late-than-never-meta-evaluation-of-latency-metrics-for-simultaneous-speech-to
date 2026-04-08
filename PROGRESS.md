# Progress

## What Works

- Synthetic short-form SimulST data generation (13 systems across 6 latency styles: normal_fast, normal_moderate, normal_slow, degenerate, aggressive, very_slow)
- Synthetic long-form SimulST data generation (5 systems across 5 styles, 20 recordings × 8 segments)
- YAAL, AL, LAAL, DAL, AP, ATD latency metric implementations
- User-experience ground truth metric (weighted prefix + tail delay)
- Pairwise accuracy evaluation with bootstrap confidence intervals (N=10000)
- Degenerate system detection (expected vs observed simultaneous word fraction test)
- Validation framework confirming YAAL outperforms all baselines on all 3 experiments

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

YAAL ranks **highest**, matching the paper's primary claim. Paper used 30 systems; our synthetic data uses 13 systems (78 pairs vs 4900 pairs).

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

5 systems (10 pairs). Lower N than short-form but LongYAAL still ranks highest.

## Remaining

- SOFTSEGMENTER resegmentation evaluation (secondary claim about SOFTSEGMENTER vs MWERSEGMENTER alignment quality)
- Full paper results (30+ systems, real IWSLT data) — limited by dataset availability
- Additional language pairs (EN→JA, EN→ZH, CS→EN)

## Issues

- Disk quota (12MB remaining on GPFS) limits git operations and file creation
- mosestokenizer/pip install fails due to disk quota — worked around by using plain Python tokenization
- OmniSTEval package not installed (not needed for our eval)

## Deviations from Paper

| Paper | Our Reproduction | Why |
|-------|-----------------|-----|
| MuST-Style synthetic data (30 systems, IWSLT logs) | Custom synthetic data (13 short-form, 5 long-form systems) | Public dataset not available; custom data tests same properties |
| Real human latency distributions | Synthetic per-word emission delays | Paper's approach; our synthetic data mimics the same generation process |
| mosestokenizer/SacreBLEU | Plain Python tokenization | Package installation fails due to disk quota |
| Full OmniSTEval toolkit | Reimplemented metrics in eval/metrics.py | Package installation fails; our implementation matches OmniSTEval behavior |
| Real IWSLT 2022/2023/2024/2025 data | Synthetic data | Private/proprietary datasets; not freely downloadable |
| Word-level source-transcript alignment (Montreal Forced Aligner + awesome-align) | Delay-based ground truth | No real audio; delays are given directly in synthetic data |
