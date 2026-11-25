# Overview

- Paper: arXiv 2509.17349, "Better Late Than Never: Meta-Evaluation of Latency Metrics for Simultaneous Speech-to-Text Translation".
- Problem: an automatic short-form latency metric (plus a degenerate-policy test) that ranks SimulST systems like true latency.
- Gym: synthetic test sets with exact true latency; a method is a per-system script `method/<name>/latency_metric.py`; the evaluators run it on every system and score pairwise ranking accuracy and degenerate-policy F1.
- Reference method: `method/yaal/`, the paper's YAAL and degenerate-policy test computed by the official OmniSTEval toolkit (`method/OmniSTEval`).
- Entry points: `scripts/evaluate_train.sh` (visible split -> `scoring/scores_train.json`), `scripts/evaluate_test.sh` (hidden split -> `scoring/scores_test.json`), `scripts/reproduce.sh` (everything).
