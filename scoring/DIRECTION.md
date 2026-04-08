# Research Direction

## Research Problem

The core question is: **can automatic latency metrics reliably approximate user-perceived delay in simultaneous speech-to-text translation (SimulST)?** This matters because SimulST systems must balance translation quality with latency, but measuring latency is hard — metrics produce inconsistent rankings across systems.

## Core Contribution

The paper's key contribution is demonstrating that existing latency metrics (AL, LAAL, DAL, AP, ATD) suffer from a structural bias related to how they handle tail words (words emitted after the segment boundary). The paper proposes YAAL, which uses a stricter cutoff to exclude tail words, achieving ~98% pairwise accuracy vs true latency in short-form settings.

## What the Scientist Must Work On

The scientist must focus on **latency metric design and evaluation** for SimulST. Acceptable directions include:

- **New or improved latency metrics** — design metrics that better approximate user-perceived delay. The scientist may propose new formulas, cutoffs, or adaptations of existing metrics (YAAL, AL, LAAL, DAL, AP, ATD).
- **Better ground truth approximations** — the paper uses word-alignment-based true latency as ground truth. The scientist may propose alternative ground truth definitions that better capture user experience.
- **Degenerate policy detection** — methods to identify systems that cheat by emitting cheap prefixes but finishing offline.
- **Long-form evaluation** — improving latency metrics for unsegmented audio streams.
- **Pairwise accuracy improvements** — increasing the fraction of system pairs where the automatic metric correctly ranks systems.

## Approach Scope

The scientist must stay within the **metric computation paradigm** — designing mathematical formulas that take as input:
- Per-word emission delays (d_i)
- Source audio length (|X|)
- Number of words in hypothesis/reference (|Y|, |Y^R|)

And produce as output a scalar latency value. The scientist may NOT:
- Train neural networks to predict latency
- Use LLMs or other learned models as the primary approach
- Switch to fundamentally different evaluation paradigms (e.g., human evaluation at scale)
- Propose model architectures for SimulST systems

## Out of Bounds

- Training ML models to predict or minimize latency (the paper is about metrics, not systems)
- Using external pretrained models or external datasets
- Modifying the evaluation protocol to make metrics look better
- Switching to a fundamentally different approach family (e.g., end-to-end neural latency prediction)
