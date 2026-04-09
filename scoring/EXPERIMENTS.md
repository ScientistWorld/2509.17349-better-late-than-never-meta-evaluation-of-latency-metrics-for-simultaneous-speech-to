# Experiments

## shortform_pairwise_accuracy

Data: generated segment-level outputs from [data/generate_benchmark.py](/home/user/data/generate_benchmark.py)

Ground truth: exact short-form true latency from known source-word end times, restricted to words emitted before the segment ends

Purpose: compare several latency metrics on the same systems when short-form boundary artifacts are present and can distort latency ranking.

## shortform_filtered_accuracy

Data: the same benchmark as above, after removing systems that clearly exploit the short-form segment boundary

Ground truth: same exact short-form true latency

Purpose: check whether the ranking gap from the first experiment mainly comes from pathological short-form boundary behavior rather than from ordinary low-latency variation.
