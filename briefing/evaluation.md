# Evaluation

How success is measured. Describe only the metrics, targets, and evaluation procedure — do NOT describe the paper's method or how they achieved these results. Think of this as a general evaluation protocol for other scientists trying to solve the same problem, where they should not see this paper's solution.

## Metrics

### Primary Evaluation: Pairwise Accuracy

The main evaluation metric is **pairwise accuracy** (also called "Accuracy" in the paper). For any two SimulST systems A and B, the pairwise comparison asks: does system A have lower latency than system B according to the automatic metric, and does this match whether A truly has lower latency?

Given:
- ΔTL = true_latency(A) − true_latency(B) — the ground-truth latency difference
- ΔM = metric(A) − metric(B) — the automatic metric's difference

The comparison is "correct" when sign(ΔTL) = sign(ΔM). Accuracy is the fraction of all system pairs where the rankings agree.

True latency (the ground-truth reference) is computed as the average delay between each target word and its corresponding source word, using word-level alignments between translation and transcript. For a given translation output Y and source audio X with timestamps d_i for each target word and d_i_src for the aligned source word:

```
TL = (1/|Y|) * sum_i (d_i - d_i_src)
```

Accuracy is evaluated with bootstrap resampling (N=10000) and reported with 95% confidence intervals.

### Secondary Metrics

- **Correlations**: Pearson and Kendall rank correlation between automatic metric values and true latency values across system pairs
- **Tail word fraction**: Fraction of output words generated after the end-of-segment signal
- **Degeneracy test**: Whether a system emits most words offline (cheap prefix, expensive tail)

### Baselines and Targets

The paper reports accuracy values for each metric across language pairs and system pair types. Target values (from the paper):

**Short-form (all system pairs):**
- YAAL: ~0.98 accuracy
- LAAL: ~0.67
- AL: ~0.64
- DAL: ~0.57
- ATD: ~0.54
- AP: ~0.73

**Short-form (after removing degenerate systems):**
- YAAL/LAAL: ~0.99
- AL: ~0.96
- DAL: ~0.97
- ATD: ~0.93
- AP: ~0.88

**Long-form (with resegmentation):**
- LongYAAL: ~0.94
- LongLAAL: ~0.94
- LongDAL: ~0.94
- LongAL: ~0.92
- LongATD: ~0.93
- StreamLAAL: ~0.82
- LongAP: ~0.71

## Evaluation Protocol

### Data Format

Each SimulST system produces a JSONL file where each line contains:
- `source`: audio identifier
- `prediction`: translated text
- `reference`: reference translation
- `delays`: list of emission timestamps (ms) for each token
- `source_length`: total audio duration (ms)

Each line is one segment. Multiple systems produce separate JSONL files.

### Short-form Evaluation

For short-form: evaluate each system's JSONL against the reference. Compute per-segment latency metrics and average them. Use bootstrap resampling over system pairs to compute accuracy.

### Long-form Evaluation

For long-form: multiple segments are concatenated into recordings. The evaluation uses resegmentation (aligning hypothesis words to reference segments) before computing latency metrics. Each recording's latency is averaged over its segments.

### System Pairs

For each language pair and test set:
1. Enumerate all unordered system pairs
2. Compute ΔTL and ΔM for each pair
3. Count how many have matching signs
4. Accuracy = correct_pairs / total_pairs

### Sensitivity Analysis

Accuracy can be broken down by:
- Language pair (EN→DE, EN→JA, EN→ZH, CS→EN)
- Same team vs different team
- Magnitude of true latency difference (small: <100ms, medium: 100-300ms, large: >300ms)
