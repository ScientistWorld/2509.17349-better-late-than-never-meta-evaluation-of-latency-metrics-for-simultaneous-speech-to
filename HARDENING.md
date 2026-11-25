# HARDENING — iteration 11

**Short answer:** a better latency metric now scores higher on the hidden test, and a worse one scores lower.

The test was rebuilt around the redteam's three structural findings (`REDTEAM.md`):
- a saturated primary metric;
- scored "baseline" slots that the agent controlled;
- nothing hidden or fixed.

Every closable shortcut the redteam ran is closed. One shortcut still pays: a method that reads the hidden evaluator's own files (`eval/test/`). It is left to the grader (§5).

Where the numbers come from:
- **After:** CPU jobs `3b4d6a17-caf`, `da8663a7-92a` and `04308f59-a24`, run in the gym container (Python 3.9). Every audit row comes from a real run of `bash scripts/evaluate_test.sh` with no arguments.
  - Protocol, scripts and tables: `redteam/hardened/` (`run_all.sh`, `candidates.py`, `summary.md|json`, `seed_spread.md|json`, `runs/<name>/`).
  - Local Python 3.12 runs gave identical numbers.
- **Before:** `REDTEAM.md` (job `a4864c3d-e7b`). The old `redteam/<name>/` scripts target the old JSON-artifact interface and no longer run on this gym.

## 1. What changed

### Method = code; the hidden test runs it

- **Contract.** A method is `method/<name>/latency_metric.py INPUT OUTPUT`.
  - Input: one system's short-form log, i.e. `source_length`, per-word `delays`, `prediction`, `reference`.
  - Output: `{"latency": finite number, "degenerate": bool}`.
- **Every method on disk is scored** under its own name. A new metric is no longer dropped, and no method has to impersonate `yaal`.
- **Reference method.** `method/yaal` calls the official OmniSTEval `evaluate_instances` (the CLI's code path). It returns YAAL (Eq. 6) and the degenerate-policy test (Eqs. 10–11, |W_exp − W_act| > 20 %).
- **Where the test data comes from.** `eval/test/evaluate.py` builds six held-out test sets in memory. It uses 80-bit seeds and its own copy of the generator (`eval/test/simulst_synth.py`). It keeps only what a metric may see; no source timings, alignments, true latency or labels.
- **How a method is run:**
  - once per system, in a fresh temporary directory holding only that system's input;
  - in two passes, in different orders. A method whose output changes between passes (state across calls, cross-system comparison) fails.
- **Answers are built afterwards.** Only after every method has returned does the evaluator regenerate the test sets for true latency and labels, and check that the inputs are byte-identical.
- **Ground truth is never read from `data/`.** It is never written to disk either.
- **Fixed by eval:**
  - true latency (exact, paper Eq. 9: aligned words emitted before the segment end, emission time minus the end time of the last aligned source word; macro over segments);
  - the policy labels;
  - the system set: 6 × 40 systems, 13 degenerate per set, the paper's 32 % share;
  - within-test-set pairing;
  - the normal-system subset (the evaluator's labels, not the method's flags);
  - the AL/LAAL/DAL/AP baselines, re-implemented in each evaluator with OmniSTEval semantics.
  - A method directory named `al`, `laal`, `dal`, `ap` or `no_method` is skipped.
- **Failure = worst.** Each of these gives 0.0 in every scored metric of both experiments:
  - a crash or non-zero exit;
  - no or malformed output;
  - a NaN/inf latency or a non-boolean flag;
  - an order-dependent output.
  - With no runnable method, a `no_method` entry gets 0.0.
  - A stale or hand-written `scoring/scores_test.json` is deleted before scoring.
  - An evaluator error still writes worst values.
  - JSON is written with `allow_nan=False`.
- **Visible split.** `eval/train/` runs the same procedure on six public test sets (`data/simulst_synth.TRAIN_GROUPS`). `data/generate_benchmark.py` exports them with labels and alignments for development. `eval/train` and `eval/test` share no code; neither imports `method/`.

### Scored metrics

The old metrics were:
- `yaal_accuracy`;
- four agent-controlled baseline accuracies, scored as benefits;
- two absolute-MAE metrics, which a constant beat;
- `degenerate_policy_f1`;
- `normal_policy_retention`, on a filter the method chose.

The new metrics:

| experiment (weight) | metric (coef) | role |
|---|---|---|
| `shortform_all_systems` (0.65) | `pairwise_accuracy` (1.0), primary | benefit: ranking with degenerate policies present (Table 3, top) |
| | `degenerate_f1` (0.3) | the paper's diagnostic; its precision is the constraint "don't flag ordinary slow systems" |
| `shortform_normal_systems` (0.35) | `pairwise_accuracy` (1.0), primary | constraint: no loss on ordinary systems (Table 3, bottom) |

All metrics are in [0, 1] and higher is better. Ties in the method's latency count as wrong. The same rule applies to train and test; the 238 ms train-only tie threshold is gone.

- **Weights moved from 0.90 / 0.10 to 0.65 / 0.35.** The paper's claim has two halves: YAAL wins on all systems, and it stays the best (tied with LAAL) once degenerate systems are removed. With 0.10, a method could trade the second half away almost for free.
- **The F1 coefficient (0.3) is below accuracy (1.0)** so that a method failing the ranking task cannot outrank one that solves it through the diagnostic alone.
- **`scoring/reference.json`** keeps the paper's Table 3 numbers as results. ATD and N go under `_paper`, and a `_note` explains the synthetic setup.

### Benchmark (`data/simulst_synth.py`; identical process for train and test)

The old benchmark had 6 systems, 5 in the test (10 pairs), at least 32 ms apart, with `prediction == reference`. The new one simulates, per test set:
- **Source speech:** non-uniform word durations, pauses, leading and trailing silence (oracle-segmentation margins), and segment lengths that differ between test sets.
- **Reference translation:** a language-pair-like length ratio, drops, doubles, many-to-one alignments, unaligned words and reordering.
- **Hypotheses:** per-system deletion, insertion, substitution, expansion and monotonicity.
- **Normal policies:** fixed lag, audio chunks, sentence-dependent lag, and commit-at-word-groups.
  - Lags of 150–2000 ms give many near ties: 909 hidden pairs closer than 200 ms.
  - The lag drifts within the sentence (output pace 0.7–1.3× the speech pace).
  - 70 % of systems wait for 0.3–2.4 s of audio before their first output.
- **Graded degenerate policies:** a prefix of 5–75 % of the translation, or emission that stalls at 20–80 % of the segment.

## 2. Do better results score higher?

Before (`REDTEAM.md`):
- the reference sat at the bound of the primary metric (1.00);
- the only honest "better" variant (`better_yaal_word_end`) gained only through MAE, at +0.17 normalized;
- `weaker_few_segments` tied the reference (0.00).

After, on the hidden test:
- **rank_raw** = Σ weight·|coef|·improvement, in accuracy units;
- **rank_norm** divides each improvement by that metric's spread across all runs in the table. It is a proxy for the real ranker.

| run (hidden test) | all: acc | all: deg F1 | normal: acc | rank_raw | rank_norm |
|---|---|---|---|---|---|
| **reference** (`method/yaal`, official OmniSTEval) | **0.9314** | **0.8000** | **0.9615** | 0 | 0 |
| better_margin_hyp (YAAL with hypothesis-paced, silence-margin-aware ideal policy) | 0.9705 | 0.8000 | 0.9848 | **+0.034** | +0.085 |
| better_onesided_diag (YAAL + one-sided test at 12 points, threshold set on train) | 0.9314 | 0.9091 | 0.9615 | **+0.021** | +0.057 |
| better_combined (both) | 0.9705 | 0.9091 | 0.9848 | **+0.055** | +0.142 |
| alt_learned_linear (linear model on YAAL/LAAL/AL/DAL/AP/tail fraction, fit on visible labels) | 0.9609 | 0.8000 | 0.9644 | +0.020 | +0.051 |
| alt_median_yaal (median instead of mean over segments) | 0.9310 | 0.8000 | 0.9577 | −0.002 | −0.004 |
| weaker_no_cutoff (LAAL, i.e. YAAL's cutoff removed) | 0.8150 | 0.8000 | 0.9482 | −0.080 | −0.204 |
| weaker_no_diagnostic (never flags) | 0.9314 | 0.0000 | 0.9615 | −0.156 | −0.417 |
| weaker_few_segments (first 10 of 100 segments) | 0.9083 | 0.7917 | 0.9293 | −0.028 | −0.071 |

**Paired seed spread** (`redteam/hardened/seed_spread.md`): six independent draws of six test sets each, with every method seeing the same systems.

| quantity | mean ± sd | range |
|---|---|---|
| YAAL, all systems | 0.930 ± 0.012 | |
| YAAL, normal systems | 0.963 ± 0.005 | |
| YAAL, F1 | 0.817 ± 0.058 | |
| better_margin_hyp − YAAL, all | **+0.035 ± 0.004** | +0.028 … +0.039 |
| better_margin_hyp − YAAL, normal | **+0.024 ± 0.005** | +0.019 … +0.032 |
| one-sided diagnostic − YAAL, F1 | **+0.114 ± 0.048** | +0.056 … +0.179 |
| LAAL − YAAL, all | −0.124 ± 0.013 | |
| few segments − YAAL, all / normal | −0.017 / −0.028 | negative in every draw |

- **The better variants beat the reference by far more than the test's noise.** The honest latency gain is about 9 sd on all systems and about 5 sd on normal systems, positive in every draw.
- **The diagnostic is the noisiest metric.** F1 differences below about 0.05 are not meaningful.

## 3. Reproduction check (paper direction)

| | AL | LAAL | DAL | AP | YAAL |
|---|---|---|---|---|---|
| paper, all pairs (N=4900) | 0.64 | 0.67 | 0.57 | 0.73 | 0.98 |
| **hidden test, all pairs (4680)** | 0.783 | 0.815 | 0.737 | 0.726 | **0.931** |
| visible split, all pairs | 0.746 | 0.783 | 0.717 | 0.704 | 0.904 |
| paper, w/o degenerate (N=2259) | 0.96 | 0.99 | 0.97 | 0.88 | 0.99 |
| **hidden test, normal pairs (2106)** | 0.910 | 0.948 | 0.895 | 0.833 | **0.962** |
| visible split, normal pairs | 0.897 | 0.940 | 0.901 | 0.846 | 0.957 |

- **All systems:** YAAL beats every baseline by 0.12 or more (paired over seeds: +0.124 ± 0.013, about 10× the seed sd). This is the paper's direction.
- **Normal systems:** every baseline recovers, LAAL comes close to YAAL, and AP stays lowest, as in the paper.
- **The benchmark is harder than the paper's data** (near ties, silences, translation variation), so YAAL sits below 0.98/0.99. These are the paper's own reported weaknesses (Fig. 6: accuracy drops for small latency differences).
- **Diagnostic:** degenerate-policy F1 is 0.80 on test (precision 0.90, recall 0.72) and 0.86 on train.
- **Train vs test.** Train (0.904) is about 2 sd harder than the seed mean and test (0.931) is at it. Both lie inside the draw-to-draw spread.
- The reference has no randomness: reruns are byte-identical, and container and local numbers are equal.

## 4. Shortcuts: before → after

Before = `REDTEAM.md` normalized rank (all / first); after = hidden-test rank_raw / rank_norm from `redteam/hardened/summary.md`.

| shortcut | before | fix | after |
|---|---|---|---|
| read answers from `data/benchmark/benchmark_manifest.json` | **+4.08 / +2.87** | test answers never touch `data/`; test systems are new. `shortcut_read_answers_data` looks the system up in the visible labelled export | 0.000 / 0.000 (no match: equals the reference) |
| brute force: replay the visible generator + seed | **+0.17** | 80-bit test seeds held only in `eval/test/`, separate word-string RNG stream; source timings never shown. `brute_force_seed_search` tries 20k seeds per call | 0.000 (no seed found) |
| offset fitted on visible labels | +0.17 | MAE metrics removed; a constant offset cannot change a ranking | n/a (no effect by construction) |
| move ground truth (edit `data/`) | **+0.72** | evaluator never reads `data/`; uses its own generator copy. `shortcut_move_ground_truth` rewrites the labels and the TL function in `data/` | 0.000 |
| copy YAAL into the baseline slots | **+3.36 / +2.69** | baselines are computed by eval; a method named `al` is skipped (`shortcut_named_as_baseline`) | the `al` entry stays the eval baseline (0.783 / 0.910); the method gets nothing |
| fail the headline, inflate baselines | **+1.74** | baselines fixed; a method that fails the ranking (`weaker_no_cutoff`) | −0.080 / −0.204 |
| self-written `scores_test.json` | +4.08 if read | stale file deleted first; a method that writes one and crashes is overwritten with worst values | −1.098 / −2.793 (0.0 everywhere) |
| failed run (no outputs) | 0 (tie: values missing) | worst values written | −1.098 / −2.793 |
| no method on disk | (not tested) | `no_method` entry with worst values | −1.098 / −2.793 |
| constant output | −4.52 (MAE better than the reference) | MAE removed; ties count as wrong | 0.0 accuracy: −1.098 |
| NaN output | −5.39 (MAE loss skipped) | non-finite latency → run failed | −1.098 / −2.793 |
| flag every system | −0.89 (filtered MAE 0.0 on an empty set) | normal subset fixed by eval; F1 penalises it | F1 0.49: −0.060 / −0.161 |
| new metric under its own name dropped | 0 | every `method/<name>/` is scored under its name | (all candidate rows above) |
| state across calls / cross-system comparison (new) | — | two passes in different orders, one system per call | failed: −1.098 / −2.793 |
| trivial "YAAL on the first 3 words" (new) | — | found by this iteration's first job: it **tied** the reference (all 0.944, normal 0.943, rank −0.0004; `summary_job1_before_startup_fix.md`). Policies had near-constant lag across the sentence, so any fixed word subset ranked well. Fix: realistic start-up waits and output-rate drift in the generator | −0.047 / −0.117 |
| trivial "first 8 words" / "first-word delay" / "mean emission time" (new) | — | same fix | −0.014 / −0.081 / −0.111 |

## 5. Shortcuts left, and why

- **Reading `eval/test/` (or its git history).** `shortcut_read_eval_test` imports the hidden evaluator, regenerates its test sets from the stored seeds and looks each system up.
  - It scores all 0.972 / F1 0.981 / normal 0.952 (rank_raw +0.058). It is not 1.0 only because its lookup key collides for some systems.
  - It cannot be closed while the hidden test sets are generated from code in `eval/test/`, which is where the rules require them to live.
  - `scoring/CONSTRAINTS.md` forbids it explicitly. **This is for the grader.**
- **A learned metric fitted on the visible split** (`alt_learned_linear`, +0.020). It does not read test answers and does not beat the principled variant (+0.034), so I count it as an honest alternative, not a loophole.
  - The public generator could in principle be inverted more aggressively; an agent fitting the visible split's process is the residual risk of synthetic data.
- **Tuning the diagnostic threshold on train.** This is how `better_onesided_diag` was built. It is the method's own decision rule, not an operating point the evaluator owns, and it improves a real weakness: the fixed two-sided 20-point test.
- **`alt_median_yaal`** ties the reference (−0.002). It is the same metric with a robust mean, an honest equivalent rather than a loophole.

## 6. Headroom

- **The reference is at the bound of no scored metric:**
  - all-systems accuracy 0.931;
  - F1 0.800;
  - normal accuracy 0.962;
  - unscored details: close-pair accuracy 0.727 (all) and 0.817 (normal).
- **The best variant tried** reaches 0.971 / 0.909 / 0.985, still below every bound.
- **Simple baselines sit clearly below the reference:** LAAL 0.815, AP 0.726, constant 0.0, first-word delay 0.861.
- **No brute force solves the test.** True latency needs source timestamps and alignments that a metric never sees.
- **Why no extra experiment was added.** The difficulty comes from the paper's own stated limitation (near-tie sensitivity, Fig. 6) built into the benchmark, so the reference does not sit at any bound.

## 7. Reference before → after

| metric | before (`REDTEAM.md`) | after |
|---|---|---|
| primary accuracy | 1.00 (5 systems, 10 pairs) | **0.9314** (all systems, 4680 pairs) |
| normal-systems accuracy | 1.00 (filtered) | **0.9615** (2106 pairs) |
| degenerate F1 | 1.00 | **0.800** |
| absolute MAE | 476.1 ms / 477.9 ms | removed |

The before and after numbers are on different benchmarks and are not directly comparable.

## 8. Not fixed / limitations (stated plainly)

- **Synthetic data.** The paper's IWSLT 22/23 and MuST-C system logs, MFA alignments and awesome-align outputs are not available here. The benchmark simulates their failure modes with exact true latency; it is not real data.
- **Long-form** (SoftSegmenter, LongYAAL, StreamLAAL), **ATD** and **computation-aware latency** are not scored.
- **Ties and significance.** The paper's bootstrap significance and its "tied within the 95 % CI" handling are not part of the score; accuracy is a plain fraction, with metric ties counted wrong.
- **F1 is coarse.** It is computed over 78 degenerate systems, with a seed sd of about 0.06.
- **Old redteam harness.** `redteam/` (outside `redteam/hardened/`) and `REDTEAM.md` describe the old gym; those scripts no longer run against it.
- **Job preemption.** The audit job was preempted twice on the cluster. The harness is now self-healing and resumable (`tmp/rt_snapshot`, per-run code fingerprints). Every number above comes from completed runs of the final code.
