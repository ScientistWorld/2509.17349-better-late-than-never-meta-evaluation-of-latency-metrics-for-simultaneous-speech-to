# Research Direction

This environment is about latency evaluation for simultaneous speech-to-text translation, not about building a better translation model.

Valid directions:

- Improve how latency is measured while keeping the same benchmark and true-latency reference.
- Improve or stress-test resegmentation for long-form evaluation.
- Analyze failure modes such as degenerate simultaneous policies or segment-boundary spillover.

Invalid directions:

- Swap the problem to pure machine translation quality.
- Replace the latency-evaluation task with an unrelated ranking model.
- Change the benchmark generator so the problem becomes trivial.
