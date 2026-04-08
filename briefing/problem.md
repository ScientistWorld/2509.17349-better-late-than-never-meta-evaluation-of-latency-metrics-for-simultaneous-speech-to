# Problem Definition

Simultaneous speech-to-text translation systems must trade off translation quality against latency. Quality is easy to score after the full utterance is known, but latency is harder: the metric must reflect when source information becomes available to a listener, not just when a model finishes emitting tokens.

The problem is to evaluate latency robustly in two settings:

- Short-form evaluation, where pre-segmented utterances create artificial end-of-segment boundaries.
- Long-form evaluation, where systems emit one continuous hypothesis and the evaluation must recover segment-level units before scoring.

Success means an automatic latency metric ranks systems the same way as a true-latency reference derived from source-word timing. The evaluation must also remain reliable when systems exploit segmentation artifacts by producing a short online prefix and delaying most words until after the segment boundary.
