# Research Direction

This environment is about latency evaluation for simultaneous speech-to-text translation, not about building a better translation model.

Valid directions:

- Propose a better latency metric for simultaneous speech-to-text translation while keeping the same benchmark and true-latency reference.
- Propose a better evaluation or ranking procedure for latency metrics on the same benchmark outputs.
- Improve or stress-test resegmentation for future long-form evaluation, provided the task remains latency meta-evaluation rather than translation modeling.
- Analyze failure modes such as degenerate simultaneous policies or segment-boundary spillover, then use those findings to design a stronger latency metric or evaluation rule.

Invalid directions:

- Swap the problem to pure machine translation quality or speech recognition quality.
- Beat the score by building a better translation system instead of a better latency metric or latency-evaluation procedure.
- Replace the latency-evaluation task with an unrelated ranking model that ignores the true-latency definition.
- Change the benchmark generator or filtering rule so the problem becomes trivial.
