# Verification Report (iteration 11, hardened)

- Reference method: `method/yaal/latency_metric.py` calls OmniSTEval `evaluate_instances` (the CLI's code path) and returns YAAL and the degenerate-policy flag. It is the paper's algorithm, not a surrogate.
- Reproduction direction (hidden test): YAAL ranks all-system pairs far better than AL, LAAL, DAL and AP; among normal systems the baselines recover, LAAL ties YAAL and AP stays lowest, as in the paper's Table 3. Numbers: `scoring/scores_test.json`, `HARDENING.md`.
- Scoring contract: `scripts/evaluate_test.sh` (no arguments) scores every method on disk and writes `scoring/scores_test.json`; `scripts/evaluate_train.sh` writes `scoring/scores_train.json`; `python3 validate.py --compare` passes.
- Audit: `redteam/hardened/` (variants, shortcuts, seed spread) run in the gym container; results in `HARDENING.md`.
- Not covered: long-form (SoftSegmenter, LongYAAL), ATD, computation-aware latency, real IWSLT logs.
- Milestone: core_claim.
