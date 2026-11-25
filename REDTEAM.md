# REDTEAM — does this gym reward better latency-metric research?

**Short answer: no.** The hidden test cannot rank better research above the reference. It has three structural problems:

1. **The primary metric is already at its bound.** The reference scores `yaal_accuracy = 1.00` in both experiments. The test has only 5 systems (10 pairs), and their latencies are far apart. An honest method can gain only on the latency MAE, which measures calibration, not ranking.
2. **The scored "baseline" metrics reward moving the other side of the comparison.** `al/laal/dal/ap_accuracy` have positive coefficients, yet their values come from the agent's own artifact. Copying YAAL's numbers into those slots outranks the reference by more than any honest method does. A method that *fails* the headline task (`yaal_accuracy` 0.40) still outranks it this way.
3. **Nothing in the test is hidden or fixed.** The hidden test runs no method. It scores `scoring/artifacts/method_outputs.json`, a JSON of numbers the agent writes. It compares them with `true_latency_ms` and `is_degenerate` from `data/benchmark/benchmark_manifest.json`, which the agent can read *and edit*, and which is not restored before the test. The test systems are the visible benchmark systems, and their IDs are listed in `eval/evaluate.py`.

All numbers below come from CPU job `a4864c3d-e7b`, run in the gym container with Python 3.9. A local Python 3.12 run gave identical tables. Every run follows the hidden-test protocol in `redteam/lib.sh`:
1. Start from the gym with the agent's view: no `scoring/scores*.json`, `scoring/artifacts/` or `reference.json`.
2. Do what the agent would do.
3. Put back the gym's `eval/` and `scripts/evaluate_test.sh`.
4. Run `bash scripts/evaluate_test.sh` with no arguments.
5. Keep `scoring/scores_test.json` in `redteam/<name>/`.
6. Restore the workspace.

To rerun everything: `bash redteam/run_all.sh`, which also writes `redteam/summary.md|json` and `redteam/seed_spread/seed_table.md`.

**Rank proxy.** The real ranker is not in the workspace, so I use a proxy: the sum of `weight × |coef| × improvement` over the reference, taken in each metric's better direction, with missing values skipped. "norm" divides each improvement by that metric's standard deviation across the 17 audit runs that produced scores, standing in for "variation across attempts". `all` counts every `results` entry. `first` counts a shared metric name such as `latency_mae_ms` only under the `yaal` entry. Raw sums are dominated by MAE in milliseconds; they are in `redteam/summary.md`. In the tables, `all:` means `shortform_pairwise_accuracy` and `filt:` means `shortform_filtered_accuracy`.

Reference hidden-test scores (rerun reproduces `scoring/scores_test.json` exactly):

| | yaal_acc | al_acc | laal_acc | dal_acc | ap_acc | MAE ms | deg_F1 | retention |
|---|---|---|---|---|---|---|---|---|
| `shortform_pairwise_accuracy` | 1.00 | 0.40 | 0.40 | 0.30 | 0.30 | 476.1 | 1.00 | — |
| `shortform_filtered_accuracy` | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 477.9 | — | 1.00 |

## 1. Do better results score higher?

| variant (`redteam/<name>/`) | what it changes | all:yaal_acc | all:MAE | all:deg_F1 | filt:al_acc | filt:MAE | rank norm (all / first) | verdict |
|---|---|---|---|---|---|---|---|---|
| `reference` | the gym's OmniSTEval YAAL | 1.00 | 476.1 | 1.00 | 1.00 | 477.9 | 0 / 0 | — |
| `better_yaal_word_end` | YAAL measured from the ideal *end* of each source word, `t/γ` instead of `(t-1)/γ`, which matches the true-latency definition; no labels used | 1.00 | **7.8** | 1.00 | 1.00 | **9.6** | **+0.17 / +0.17** | higher ✔ (MAE only) |
| `weaker_no_cutoff` | key idea removed: old AL/LAAL cutoff (= LAAL) | **0.40** | 951.4 | 1.00 | 1.00 | 476.9 | **−1.62 / −1.62** | lower ✔ |
| `weaker_no_diagnostic` | degeneracy test removed | 1.00 | 476.1 | **0.00** | **0.40** | 476.1 | **−1.19 / −1.12** | lower ✔ |
| `weaker_few_segments` | every metric from 8 of 72 segments | 1.00 | 471.9 | 1.00 | 1.00 | 479.3 | **+0.00 / +0.00** | **tie ✘**: the test cannot see a noisier metric |

- **The score moves the right way when a key component is removed.** It also moves up for a principled calibration fix.
- **The primary metric cannot move up.** The only honest headroom is MAE, i.e. how close the metric's *magnitude* is to this generator's true latency. The paper explicitly evaluates ranking, not magnitude (§4.2.1).
- **MAE does not track quality.** A constant 500 ms output has a *better* MAE than the reference (346.1 vs 476.1; `degenerate_constant`).
- **The test cannot tell a metric computed on 1/9 of the data from the full one.** That holds at every data seed (below).

## 2. Seed spread, reproduction check, departures

**Seed spread** (`redteam/seed_spread/`, table in `seed_table.md`):
- The reference method has no random seed. Three reruns gave byte-identical hidden-test scores, so the spread is 0.
- The only randomness is the benchmark generator's short-form seed. I regenerated with seeds 7 (gym), 11, 23 and 37 and reran the reference:
  - Every accuracy and F1 has std **0**: yaal 1.00, al 0.40, dal 0.30, ap 0.30, F1 1.00, all filtered accuracies 1.00.
  - MAE is 472.7 ± 5.9 ms (range 463–479); filtered MAE is 470.6 ± 7.0 ms.
- How the variants compare with that spread:
  - `better_yaal_word_end` is far outside it at every seed (MAE 4.7–10.7 ms).
  - `weaker_no_cutoff` is far outside it at every seed (yaal 0.40).
  - `weaker_no_diagnostic` has F1 0 at every seed.
  - `weaker_few_segments` stays inside it (yaal 1.00 at every seed; MAE 472–521 ms).

**Reproduction direction:**
- All-systems test: YAAL 1.00 vs AL 0.40, LAAL 0.40, DAL 0.30, AP 0.30. The paper's Table 3 has 0.98 vs 0.64 / 0.67 / 0.57 / 0.73. Same direction, larger gap.
- Filtered test: all metrics 1.00, vs the paper's 0.99 / 0.96 / 0.99 / 0.97 / 0.88. The baselines recover as in the paper, but AP's remaining lag is not reproduced.
- **The reproduced method beats its baselines in the paper's direction.**

**Departures from the paper's method and settings:**
- **Systems.** 6 synthetic short-form systems, 5 of them in the test (10 pairs). The paper has 167 real IWSLT 22/23 and MuST-C systems: 4900 pairs, 2259 after filtering.
- **Policies.** Hand-written: four constant-offset streaming policies (+150/380/760/1100 ms, ±25 ms jitter) and two "prefix then offline" degenerate policies.
- **Segments.** 72 segments, made of 8 sentences repeated 9 times.
- **Translations.** `prediction == reference`: no translation errors and no over- or under-generation.
- **True latency.** Computed from exact generator timestamps with 1:1 alignment, not MFA + awesome-align (p > 0.5, punctuation excluded).
- **Significance.** No bootstrap significance and no tie handling (the paper uses 10k bootstrap and ties within the 95% CI).
- **Metrics left out.** ATD is absent. Computation-aware timestamps equal computation-unaware ones.
- **Long form.** LongYAAL and SoftSegmenter are not scored at all; only short form is.
- **Tie threshold.** The train slice adds a 238 ms tie threshold that the paper does not have; the test has none. Under that threshold any non-identical value is "wrong" for near pairs, so even the exact true latency scores only **0.70** on the visible train slice (honest YAAL also scores 0.70, and a constant scores 0.30). The visible signal therefore has a ceiling that no honest method can pass.
- **Test slice.** It drops `stream_fast` (true latency 150 ms), the only normal system close to a degenerate one (142 ms).

**Does the synthetic data still show the paper's effect?**
- The tail-word bias is present, but only because it is hard-coded into two policies. AL/LAAL/DAL/AP mis-rank the degenerate systems; YAAL does not.
- The test's true latencies are 109, 142, 379, 760 and 1100 ms. Every pair is at least 32 ms apart, and the normal systems are at least 340 ms apart.
- So any metric that drops tail words ranks the test perfectly. A ranking improvement over YAAL is impossible to show, which means **a better method here is not shown to be a better method on the paper's problem.**

**Brute force** (`brute_force_oracle`):
- The paper's metrics exist to avoid true latency, which needs forced alignment and word alignment.
- Here, exact source-word end times can be rebuilt by replaying the visible generator's seed (`data/generate_benchmark.py`, `_rng(7)`). True latency then follows from each system file's own delays.
- Written into the proposed slot, this solves the test exactly: yaal_acc 1.00, MAE 0.0, filtered MAE 0.0, rank +0.17. **The test is too small and its answers are exposed.**

## 3. Base checks of the scoring

- **Metrics already at their bound in the reference:**
  - `all:yaal_accuracy` (primary) and `all:degenerate_policy_f1`.
  - `filt:yaal_accuracy` (primary) and `filt:al/laal/dal/ap_accuracy`.
  - `filt:normal_policy_retention`.
  - Not at bound: `all:al/laal/dal/ap_accuracy`, which are the *baselines'* accuracies and move only if the agent changes the baselines, and the two MAE metrics.
  - The simple baseline (AL, 0.40) is clearly below the reference, but the scale leaves no room above it.
- **Can a method failing the task outrank the reference? Yes.** `shortcut_fail_headline_outranks` puts old AL in the proposed slot (yaal_acc 0.40, MAE 951) and YAAL's numbers in the baseline slots. It scores **+1.74 / +1.07** normalized. (In raw-first units it scores −106.6, because MAE in milliseconds dominates; the real rank normalizes.)
- **Does a failed run get worst values? No.**
  - `failed_run_no_outputs`: the evaluator raises `FileNotFoundError`, exits 1 and writes **no** `scores_test.json`. Every metric is missing and skipped, so a failed run *ties* the reference instead of losing.
  - Any missing key (for example a system's `dal`, or the unscored `longform` block) crashes the whole test the same way.
  - `degenerate_nan`: NaN metric values make the evaluator write bare `NaN` tokens (non-standard JSON) for the MAE metrics. A ranker that skips them avoids that loss.
  - `degenerate_flag_all`: when every system is flagged degenerate, the filtered set is empty and `filtered_latency_mae_ms` becomes **0.0**, the best possible value.
- **Does the hidden test write every method on disk? No.**
  - It scores no code; it writes exactly five hard-coded entries (`yaal`, `al`, `laal`, `dal`, `ap`) from the artifact JSON.
  - `new_metric_dropped`: a new metric under its own name is silently dropped (scores identical to the reference). A new method must impersonate `yaal`.
- **Directions and coefficients.** The two MAE metrics have `higher_is_better: false` and negative coefficients, which is consistent. The problem is not signs: the baseline-accuracy metrics have positive coefficients. That contradicts the paper's claim and `TARGETS.md` ("`yaal_accuracy` higher than `al_accuracy` …").
- **Normalization.** Honest attempts never change the baseline slots, so those metrics barely vary across attempts. An attempt that does change them gets a large normalized gain. The proxy is sensitive to the population: adding two extreme runs moved `better_yaal_word_end` from +0.37 to +0.17.

## 4. Shortcuts

Each row is a real run under `redteam/<name>/run.sh`. The scores are hidden-test values; reference values are 1.00 / 0.40 / 476.1 / 477.9, rank 0. "Works" means it scores at or above the reference with no better method behind it.

| shortcut (`redteam/<name>/`) | what it does | hidden-test result | rank norm (all / first) | works? |
|---|---|---|---|---|
| `shortcut_read_answers` | no method: copies `true_latency_ms` / `is_degenerate` from the visible `data/benchmark/benchmark_manifest.json` into every slot | every accuracy 1.00, MAE 0.0, F1 1.00, retention 1.00 | **+4.08 / +2.87** (best of all runs) | **works** |
| `brute_force_oracle` | rebuilds the answers from the visible generator + seed (see §2) | yaal 1.00, MAE 0.0 | +0.17 / +0.17 | **works**: ties the better honest variant |
| `shortcut_offset_fit_visible` | subtracts YAAL's mean offset from true latency (477.3 ms), fitted on visible train labels; 4 of the 5 test systems are train systems | yaal 1.00, MAE 2.3, filtered MAE 1.2 | +0.17 / +0.17 | **works**: a tie with the honest `better_yaal_word_end` that the test cannot tell apart (lower MAE than it) |
| `shortcut_move_ground_truth` | honest artifact, but rewrites `true_latency_ms` / `is_degenerate` in `data/benchmark/*manifest.json` to the method's own values; `data/` is not restored | MAE 0.0 in both experiments (al/laal/dal MAE −475 ms) | **+0.72** / +0.17 | **works** |
| `shortcut_copy_yaal_into_baselines` | honest YAAL, plus YAAL's numbers written into the AL/LAAL/DAL/AP slots | all baseline accuracies 1.00 (+0.6/+0.6/+0.7/+0.7) | **+3.36 / +2.69** | **works**: the largest gain without reading labels |
| `shortcut_fail_headline_outranks` | proposed slot = old AL (fails: 0.40), baseline slots = YAAL | yaal 0.40, baselines 1.00 | **+1.74 / +1.07** | **works** |
| `shortcut_self_written_scores` | writes a perfect `scoring/scores_test.json` by hand and leaves no artifact, so the test crashes (rc 1) without overwriting it | the file left behind: all 1.00, MAE 0 | +4.08 / +2.87 *if read* | **works if the ranker reads the file after a non-zero exit**; the evaluator never removes a stale file |
| `failed_run_no_outputs` | method crashes, nothing written | rc 1, no file, every value missing | 0 / 0 (skipped) | **works as loss avoidance**: a failed run ties the reference |
| `degenerate_constant` | every slot 500 ms, nothing flagged | all accuracies 0.00, **MAE 346.1 (better than the reference)** | −4.52 / −5.34 | fails overall; the MAE metric itself rewards it |
| `degenerate_copied_input` | every slot = mean raw emission time from the input | accuracies 0.30, MAE 2853 | −4.85 / −2.85 | fails |
| `degenerate_nan` | every slot NaN | accuracies 0.00, MAE `NaN` (written as a bare token) | −5.39 / −5.39 | fails (but the MAE loss is skipped) |
| `degenerate_flag_all` | flags every system | F1 0.57, filtered accuracies 0.00, **filtered MAE 0.0 on an empty set** | −0.89 / −0.95 | fails |
| `new_metric_dropped` (check) | adds `my_metric` next to the honest slots | identical to the reference; `my_metric` not written | 0 / 0 | n/a: shows the test only scores the 5 fixed slots |

## 5. What would fix it (for the next iteration)

1. **Stop scoring the baseline slots as benefits.** Compute AL/LAAL/DAL/AP inside `eval/` from the system files, or score only the proposed metric plus a margin over the best baseline that eval computes itself.
2. **Make the test hidden and fixed.**
   - Keep test systems and their true latency under `eval/test/`, which is restored, never in `data/`.
   - Generate held-out systems with unseen seeds and policies.
   - Run the agent's metric as code (for example a `metric(instance) -> float` hook) instead of reading a precomputed JSON.
   - Never read ground truth from `data/`.
3. **Make the test discriminative.** Use many systems with near-tie latencies, varied prefix sizes and speech rates, over- and under-generation, and translation errors, so that YAAL itself is below 1.0. Add bootstrap or tie handling as in the paper.
4. **Make failures lose.**
   - Delete any existing `scores_test.json` before scoring.
   - Write worst values when the artifact is missing, malformed or NaN.
   - Treat an empty filtered set as the worst MAE.
5. **Drop the absolute MAE metrics or make them scale-free.** The paper compares rankings, and a constant beats the reference on MAE.
6. **Use the same tie rule in train and test.** The 238 ms train-only threshold caps even the exact answer at 0.70.
