# Experiments

## shortform_pairwise_accuracy

Data: generated segment-level outputs from [data/generate_benchmark.py](/home/user/data/generate_benchmark.py)

Method under test: YAAL against AL, LAAL, DAL, and AP on the same systems

Ground truth: exact short-form true latency from known source-word end times, restricted to words emitted before the segment ends

## shortform_filtered_accuracy

Data: same as above, after filtering systems marked `degenerate_policy=YES` by OmniSTEval

Method under test: whether YAAL's advantage mostly comes from correctly handling degenerate policies

Ground truth: same exact short-form true latency

## longform_pairwise_accuracy

Data: generated recording-level outputs plus reference segmentation

Method under test: LongYAAL against LongAL, LongLAAL, LongDAL, and LongAP after SOFTSEGMENTER resegmentation

Ground truth: exact long-form true latency from known source-word end times, restricted to words emitted before the end of the recording
