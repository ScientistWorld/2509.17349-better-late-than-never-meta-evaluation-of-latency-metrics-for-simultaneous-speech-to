"""Minimal BLEU scorer shim for latency-only evaluations."""


class _Score:
    score = 0.0


class BLEU:
    def __init__(self, *args, **kwargs):
        pass

    def corpus_score(self, *args, **kwargs):
        return _Score()
