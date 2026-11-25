# Progress

## Current state (iteration 11, hardened)

- **Problem:** short-form latency meta-evaluation (paper Table 3 and Sec. 5). A method is a per-system latency metric plus a degenerate-policy test, run as code: `method/<name>/latency_metric.py`.
- **Reference:** `method/yaal`, the official OmniSTEval YAAL plus degeneracy test.
- **Benchmark:** synthetic test sets with exact true latency (`data/simulst_synth.py`). Six visible sets (`scripts/evaluate_train.sh`) and six hidden sets (`scripts/evaluate_test.sh`, defined in `eval/test/`), each 40 systems × 100 segments.

## Results (hidden test, `scoring/scores_test.json`)

| | YAAL | LAAL | AL | DAL | AP |
|---|---|---|---|---|---|
| all systems, pairwise accuracy | **0.931** | 0.815 | 0.783 | 0.737 | 0.726 |
| normal systems, pairwise accuracy | **0.962** | 0.948 | 0.910 | 0.895 | 0.833 |

Degenerate-policy F1 (YAAL test): 0.800.

The paper's direction is reproduced:
- YAAL ≫ the baselines with degenerate systems present;
- the baselines recover without them;
- LAAL comes close to YAAL and AP stays lowest.

Honest variants beat the reference well beyond the seed noise (`HARDENING.md`, `redteam/hardened/seed_spread.md`).

## Not covered

Long-form (SoftSegmenter, LongYAAL), ATD, computation-aware latency, real IWSLT logs.

## History

Earlier iterations used a 6-system synthetic benchmark scored from a method-written JSON. `REDTEAM.md` documents why that test could not rank research, and `HARDENING.md` documents the rebuild.
