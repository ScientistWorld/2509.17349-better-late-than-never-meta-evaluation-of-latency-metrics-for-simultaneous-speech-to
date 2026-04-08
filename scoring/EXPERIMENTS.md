# Experiment Overview

This file describes, at a high level, what each experiment in `scores.json` is trying to establish. It is for future scientist agents who should understand the purpose of each experiment WITHOUT learning the paper's method.

## shortform_pairwise_accuracy

Tests whether latency metrics for simultaneous speech-to-text translation can accurately rank systems by their true latency. In the short-form setting, SimulST systems process pre-segmented audio chunks. The key question is: when we compare two systems, does the latency metric correctly identify which system has lower user-perceived delay? This uses pairwise comparison — for every pair of systems, we check whether the metric ranks them in the same order as ground-truth latency. Accuracy is the fraction of correctly ranked pairs.

## shortform_filtered_accuracy

Tests the same question as `shortform_pairwise_accuracy` but after removing systems that exhibit a degenerate simultaneous policy — where a system emits only a cheap prefix quickly, then finishes most translation offline (after the segment ends). These degenerate systems can distort latency measurements because they appear low-latency on the prefix but have high overall delay. This experiment establishes that metrics should be evaluated on well-behaved systems where the full translation is produced simultaneously.

## longform_pairwise_accuracy

Tests whether latency metrics work on unsegmented, continuous audio streams (the long-form regime). In this setting, a system processes a long recording without pre-defined sentence boundaries. Evaluating latency on long streams is harder because existing metrics assume uniform word duration and monotonic alignment, which breaks down on longer audio. The experiment tests whether metrics can still accurately rank systems by true latency in this more challenging regime.
