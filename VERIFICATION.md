# Verification Report

## Initial Assessment

The workspace was in a usable but overstated state. The packaged evaluation code ran, import separation was clean, and the short-form synthetic benchmark supported the paper's core short-form claim. However, the active scoring contract still included a long-form experiment that the workspace itself described as non-discriminative, and several method-safe documents leaked the proposed method by name. The claimed `majority` milestone was not justified by the actual reproduced evidence.

## Issues Found

- Critical: `scoring/scores.json` included `longform_pairwise_accuracy` even though the current synthetic long-form benchmark does not separate the proposed metric from weak baselines. Keeping it in active gym scoring would reward a non-discriminative setup.
- Minor: `scoring/EXPERIMENTS.md`, `scoring/TARGETS.md`, `scoring/CONSTRAINTS.md`, and `scoring/DIRECTION.md` leaked method names and method-specific framing that are unsafe for from-scratch mode.
- Minor: `scoring/reference.json` weights and coefficients gave too much active scoring mass to supporting experiments relative to the main short-form result.

## Fixes Applied

- Removed `longform_pairwise_accuracy` from `scoring/scores.json` so the gym only scores the reliable short-form reproduction.
- Reweighted `scoring/reference.json` so the main short-form experiment dominates the renormalized gym score, the filtered short-form experiment remains supporting evidence, and long-form stays reference-only context.
- Rewrote the scoring documentation to keep `scoring/EXPERIMENTS.md` method-agnostic and the other gym-guidance files high-level and safer for from-scratch use.

## Final Judgment

This workspace is usable as a short-form latency-metric gym, not as a full paper gym. A scientist agent can work meaningfully in both improve and from-scratch modes on the packaged short-form benchmark, but the long-form portion should be treated as unfinished reference context rather than an active scored target.

- Milestone: core_claim
- Ready for gym use: partial
- Confidence: medium
- Key limitation: the scored gym covers only the synthetic short-form core claim; long-form remains unscored context.
