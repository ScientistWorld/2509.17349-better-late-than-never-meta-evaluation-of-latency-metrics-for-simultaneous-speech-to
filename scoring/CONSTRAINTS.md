# Constraints

- Keep the exact true-latency definition fixed: word-level source end times define the reference latency, and comparison is by pairwise ranking accuracy against that reference.
- Keep the benchmark generator fixed to [data/generate_benchmark.py](/home/user/data/generate_benchmark.py) with the same generated benchmark contents under `data/benchmark/`. Do not swap in different systems, different segment layouts, or different pathology frequencies when comparing methods.
- Keep the scored experiment set fixed to the two short-form experiments currently present in [scoring/scores.json](/home/user/scoring/scores.json): `shortform_pairwise_accuracy` and `shortform_filtered_accuracy`.
- Keep the pathology filter fixed. `shortform_filtered_accuracy` must continue to evaluate the same benchmark after removing the same class of clearly pathological boundary-exploiting systems.
- Do not change the data scale, number of systems, or benchmark composition to make the task easier. Simply adding more benign systems or removing hard pathological cases from the primary experiment is not a valid improvement.
- Do not change the metric interface. A candidate method must still consume the same benchmark outputs and be scored through [scripts/evaluate.sh](/home/user/scripts/evaluate.sh) and [eval/evaluate.py](/home/user/eval/evaluate.py).
- Do not make the synthetic benchmark trivial. Any modification that drives nearly all metrics to near-perfect scores on `shortform_pairwise_accuracy` is invalid because it destroys the gym's ability to separate methods.
- Any future long-form extension must preserve resegmentation before scoring; raw unsegmented comparisons are outside the evaluation contract.
