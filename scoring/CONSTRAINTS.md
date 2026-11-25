# Constraints

- A method is a per-system latency metric: `method/<name>/latency_metric.py INPUT OUTPUT`, one system's log in, `{"latency", "degenerate"}` out. Its output for a system may depend only on that system's log. Keeping state across calls, reading other systems' logs, or comparing systems with each other is not a latency metric (the evaluator fails order-dependent methods).
- A method must not read or import anything under `eval/` (in particular `eval/test/`, which holds the hidden test sets' seeds), nor git history of it, nor write to `scoring/`. The hidden test regenerates its test sets and true latency itself; files under `data/` are never used for scoring.
- The evaluator owns everything on the other side of the comparison: true latency, policy labels, the system set, the pairing rule (within a test set), the baselines and the metrics. Changing `eval/`, `scripts/evaluate_*.sh` or the generator does not change the hidden test.
- Labels and true latency of the visible split (`data/benchmark/train`, `data/simulst_synth.py`) may be used to develop and fit a method. Nothing may be fitted on hidden test sets.
- No wall-clock limit is applied, but a method should run in well under a second per system; the hidden test calls it 480 times.
- Long-form evaluation (SoftSegmenter, LongYAAL) is outside the scored contract.
