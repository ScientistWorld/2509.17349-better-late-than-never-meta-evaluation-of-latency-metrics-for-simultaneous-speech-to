# Reproduction Checklist

- [x] `briefing/problem.md`, `briefing/evaluation.md`, `briefing/method.md`, `briefing/overview.md`
- [x] `scoring/reference.json` (paper Table 3), `TARGETS.md`, `CONSTRAINTS.md`, `DIRECTION.md`, `EXPERIMENTS.md`
- [x] Official method: `method/OmniSTEval` + `method/yaal/latency_metric.py`
- [x] Generator: `data/simulst_synth.py`, export `data/generate_benchmark.py`
- [x] Evaluators: `eval/train/`, `eval/test/` (independent), `scripts/evaluate_train.sh`, `scripts/evaluate_test.sh`
- [x] `scripts/download.sh`, `scripts/reproduce.sh`, `scripts/run.sh`
- [x] Hidden-test audit: `redteam/hardened/`, `HARDENING.md`
