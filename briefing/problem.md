# Problem Definition

What problem does this paper address? Write this so that someone with no knowledge of the paper can understand what needs to be solved and how success is measured.

Do NOT describe the paper's method or solution here — only the problem itself. Think about if a future scientist agent tries to solve this problem from scratch without knowing what approach the paper took. If you leak the solution, you compromise the benchmark.

## Research Question

Simultaneous speech-to-text translation (SimulST) systems produce translations incrementally as they listen to speech. Evaluating how well these systems work requires measuring two things: (1) translation quality (how accurate is the translation?) and (2) latency (how much delay is there between the original speech and the translation appearing?). While translation quality evaluation is well-established, measuring latency is challenging. Existing latency metrics produce inconsistent rankings between systems, making it unclear which system is truly faster. This inconsistency is especially problematic when evaluating short segments with artificial boundaries, and worsens for long, unsegmented audio streams.

## Why It Matters

Accurate latency measurement is critical for designing and comparing SimulST systems. If metrics give inconsistent rankings, researchers may choose the wrong system or optimize in the wrong direction. Since real-world applications require both good quality and low latency, unreliable metrics hinder progress in this field.

## Success Criteria

A successful latency metric for SimulST should:
- Produce rankings of systems that closely match the ground-truth ranking based on actual user-perceived delay
- Work consistently across different language pairs, test sets, and system types
- Be robust to systems that cheat by appearing simultaneous at first but finishing most translation offline
- Extend gracefully from short segmented audio to long unsegmented audio streams
- Enable fair comparison between systems from different teams and configurations
