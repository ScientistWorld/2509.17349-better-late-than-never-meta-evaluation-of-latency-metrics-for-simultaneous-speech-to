# Overview

- Paper: 2509.17349, "Better Late Than Never: Meta-Evaluation of Latency Metrics for Simultaneous Speech-to-Text Translation"
- Core idea: existing SimulST latency metrics are biased by segmentation artifacts; YAAL, LongYAAL, and SOFTSEGMENTER reduce that bias
- Packaged reproduction: the official OmniSTEval implementation plus a synthetic benchmark with exact true latency and the paper's failure modes
- Main deliverable: `scripts/evaluate.sh` runs OmniSTEval on bundled official examples and on the synthetic benchmark, then writes `scoring/scores.json`
