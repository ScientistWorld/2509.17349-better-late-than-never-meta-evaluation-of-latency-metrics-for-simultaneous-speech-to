# Experiments

## shortform_pairwise_accuracy

Data: generated segment-level outputs from [data/generate_benchmark.py](/home/user/data/generate_benchmark.py)

Ground truth: exact short-form true latency from known source-word end times, restricted to words emitted before the segment ends

Purpose: compare several latency metrics on the same systems when degenerate short-form behaviors are present.

## shortform_filtered_accuracy

Data: same benchmark as above, after filtering systems marked `degenerate_policy=YES`

Ground truth: same exact short-form true latency

Purpose: check whether the ranking gap from the first experiment mainly comes from systems that exploit end-of-segment artifacts.
