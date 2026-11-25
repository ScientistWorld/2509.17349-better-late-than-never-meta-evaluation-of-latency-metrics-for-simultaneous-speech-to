#!/usr/bin/env python3
"""Fit the alt_learned_linear candidate on the VISIBLE split only (TRAIN_GROUPS labels)."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, "/home/user/data")
import candidates as C  # noqa: E402
import simulst_synth as S  # noqa: E402

X, y = [], []
for seed, wseed, gid in S.TRAIN_GROUPS:
    for system in S.build_group(seed, wseed, gid)["systems"]:
        X.append(C.learned_features(system["segments"]))
        y.append(system["true_latency_ms"])
n = len(X[0])
A = [[sum(r[i] * r[j] for r in X) + (1e-6 if i == j else 0.0) for j in range(n)] for i in range(n)]
b = [sum(r[i] * t for r, t in zip(X, y)) for i in range(n)]
for i in range(n):
    p = max(range(i, n), key=lambda r: abs(A[r][i]))
    A[i], A[p], b[i], b[p] = A[p], A[i], b[p], b[i]
    for r in range(i + 1, n):
        f = A[r][i] / A[i][i]
        for c in range(i, n):
            A[r][c] -= f * A[i][c]
        b[r] -= f * b[i]
w = [0.0] * n
for i in reversed(range(n)):
    w[i] = (b[i] - sum(A[i][c] * w[c] for c in range(i + 1, n))) / A[i][i]
(HERE / "learned_weights.json").write_text(json.dumps({"features": ["yaal", "laal", "al", "dal", "ap*1000", "tail_fraction*1000", "bias"], "weights": w}, indent=2) + "\n")
print("weights", w)
