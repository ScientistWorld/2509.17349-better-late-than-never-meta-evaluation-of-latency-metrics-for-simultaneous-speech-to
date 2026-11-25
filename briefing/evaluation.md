# Evaluation

## What a method must provide

A method is a directory `method/<name>/` with an executable `latency_metric.py`:

    python3 method/<name>/latency_metric.py INPUT_JSON OUTPUT_JSON

`INPUT_JSON` is one system's log on one test set:

    {"segments": [{"source_length": 5123.4,            # segment duration, ms
                   "delays": [812.0, 1203.5, ...],     # emission time per hypothesis word, ms
                   "prediction": "w123 w456 ...",      # hypothesis words, space separated
                   "reference": "w123 w789 ..."}, ...]}

Words emitted after the whole segment was read have `delay == source_length`. The method writes `{"latency": <finite number, larger = slower>, "degenerate": true|false}` to `OUTPUT_JSON`. Every directory under `method/` with a `latency_metric.py` (except names starting with `_` or `.`, and the reserved names `al`, `laal`, `dal`, `ap`) is scored as its own method.

The evaluator calls the script once per system, in a fresh temporary directory that holds only that system's input, and does this twice in two different orders. A method fails, and gets the worst value (0.0) in every scored metric, if any call exits non-zero, writes no or malformed output, returns a non-finite latency or a non-boolean flag, or returns a different result the second time.

## Data

Synthetic short-form test sets with exact true latency (see `data/simulst_synth.py`). Each test set has 100 segments and 40 systems that translate the same segments; 13 of the 40 follow a degenerate policy. Source speech has non-uniform word durations, pauses and leading/trailing silence; references and hypotheses differ in length and word order; systems use several emission policies with drifting lag and minimum start-up context. The visible split (`scripts/evaluate_train.sh`, exported with labels and alignments to `data/benchmark/train/`) has six test sets; the hidden test has six other test sets from the same process.

## True latency

For every hypothesis word that is aligned to at least one source word and is emitted strictly before the end of its segment: emission time minus the end time of the last aligned source word. Averaged over those words in a segment, then over segments (segments with no such word are skipped).

## Scored metrics

Pairs are formed only between systems of the same test set.

| experiment | metric | meaning |
|---|---|---|
| `shortform_all_systems` (weight 0.65) | `pairwise_accuracy` (coef 1.0) | fraction of system pairs ordered by the method's latency as by true latency, all 40 systems per test set; ties count as wrong |
| | `degenerate_f1` (coef 0.3) | F1 of the per-system degenerate flags against the ground-truth policy labels |
| `shortform_normal_systems` (weight 0.35) | `pairwise_accuracy` (coef 1.0) | the same accuracy over pairs of normal systems only (the evaluator's labels, not the method's flags) |

All metrics are higher-is-better and lie in [0, 1]. The evaluator also reports, for comparison, the accuracies of AL, LAAL, DAL and AP that it computes itself, and unscored details (accuracy on pairs whose true latencies differ by less than 200 ms, precision and recall of the flags) under `_meta`.
