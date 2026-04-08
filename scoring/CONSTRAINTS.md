# Constraints

- Keep the exact true-latency definition and pairwise-accuracy comparison protocol fixed.
- Keep the benchmark protocol fixed: the same synthetic benchmark generator in [data/generate_benchmark.py](/home/user/data/generate_benchmark.py), exact true-latency definition, and pairwise-accuracy computation.
- Do not change the references or segmentation files under `data/benchmark/` between methods being compared.
- Improvements must respect the same system set and data scale. Simply adding more systems or changing the benchmark distribution is not a valid way to "beat" the score.
- Any future long-form extension must preserve resegmentation before scoring; raw unsegmented comparisons are outside the evaluation contract.
