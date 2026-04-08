# Constraints

- Use the bundled `method/OmniSTEval` implementation for YAAL, LongYAAL, and SOFTSEGMENTER. Replacing them with a learned surrogate or custom approximation does not count as progress.
- Keep the benchmark protocol fixed: the same synthetic benchmark generator in [data/generate_benchmark.py](/home/user/data/generate_benchmark.py), exact true-latency definition, and pairwise-accuracy computation.
- Do not change the references or segmentation files under `data/benchmark/` between methods being compared.
- Long-form evaluation must continue to use resegmentation. Comparing on raw unsegmented outputs is outside this environment's contract.
- Improvements must respect the same system set and data scale. Simply adding more systems or changing the benchmark distribution is not a valid way to "beat" the score.
