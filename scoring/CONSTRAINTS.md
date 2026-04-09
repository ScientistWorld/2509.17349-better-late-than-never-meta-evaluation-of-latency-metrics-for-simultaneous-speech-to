# Constraints

- Keep the exact true-latency definition and pairwise-accuracy comparison protocol fixed.
- Keep the benchmark protocol fixed: the same synthetic benchmark generator in [data/generate_benchmark.py](/home/user/data/generate_benchmark.py), exact true-latency definition, and pairwise-accuracy computation.
- Keep the scored experiment set fixed to the two short-form experiments currently present in [scoring/scores.json](/home/user/scoring/scores.json): `shortform_pairwise_accuracy` and `shortform_filtered_accuracy`.
- Do not change the references or segmentation files under `data/benchmark/` between methods being compared.
- Improvements must respect the same system set and data scale. Simply adding more systems or changing the benchmark distribution is not a valid way to "beat" the score.
- Do not make the synthetic benchmark easier. In particular, changes that cause all latency metrics to become nearly perfect on the primary experiment are invalid because they destroy the benchmark's ability to separate methods.
- Any future long-form extension must preserve resegmentation before scoring; raw unsegmented comparisons are outside the evaluation contract.
