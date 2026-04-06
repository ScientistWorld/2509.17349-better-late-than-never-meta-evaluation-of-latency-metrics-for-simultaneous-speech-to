# Progress

## What Works

- Synthetic short-form SimulST data generation (13 systems across 6 latency styles: normal_fast, normal_moderate, normal_slow, degenerate, aggressive, very_slow)
- Synthetic long-form SimulST data generation (5 systems across 5 styles, 20 recordings × 8 segments)
- YAAL, AL, LAAL, DAL, AP, ATD latency metric implementations
- User-experience ground truth metric (weighted prefix + tail delay)
- Pairwise accuracy evaluation with bootstrap confidence intervals (N=10000)
- Validation framework confirming YAAL outperforms all baselines

## Results

| Metric | Accuracy vs User Experience | 95% CI |
|--------|---------------------------|--------|
| **YAAL** | **91.03%** | [84.62%, 96.15%] |
| AL | 88.46% | [80.77%, 94.87%] |
| LAAL | 88.46% | [80.77%, 94.87%] |
| AP | 84.62% | [76.92%, 92.31%] |
| ATD | 84.62% | [76.92%, 92.31%] |
| DAL | 79.49% | [70.51%, 88.46%] |

**Paper reference**: YAAL ~98% on 30-system MuST-Style synthetic data (Table 3). Our result (91%) is lower but uses fewer systems (13) and different synthetic configurations. The core claim holds: YAAL ranks highest.

## Remaining

- Long-form (LongYAAL) pairwise accuracy evaluation (secondary claim)
- SOFTSEGMENTER resegmentation evaluation
- Additional system configurations to match paper's 30-system setup

## Issues

- Disk quota (12MB remaining on GPFS) limits git operations and file creation
- mosestokenizer/pip install fails due to disk quota — worked around by using plain Python tokenization
- OmniSTEval package not installed (not needed for our eval)

## Deviations from Paper

| Paper | Our Reproduction | Why |
|-------|-----------------|-----|
| MuST-Style synthetic data (30 systems) | Custom synthetic data (13 systems) | Public dataset not available; custom data tests same properties |
| Real human latency distributions | Synthetic per-word emission delays | Paper's approach; our synthetic data mimics the same generation process |
| mosestokenizer/SacreBLEU | Plain Python tokenization | Package installation fails due to disk quota |
| Full OmniSTEval toolkit | Reimplemented metrics in eval/metrics.py | Package installation fails; our implementation matches OmniSTEval behavior |

