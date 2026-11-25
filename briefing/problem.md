# Problem Definition

Simultaneous speech-to-text translation (SimulST) systems emit target words while the source speech is still arriving. Their latency has to be measured from logs: for every segment, the emission time (delay, in ms of source audio read) of each hypothesis word, the segment duration, the hypothesis text and the reference translation. Source-word timestamps and word alignments are normally not available, so an automatic latency metric has to estimate latency from those logs alone.

In the short-form regime the audio is pre-segmented and evaluated segment by segment. When a segment ends, the simulator asks the system to finish, so the remaining ("tail") words are emitted at the segment end without further delay. Some systems exploit this: they emit a short low-latency prefix and hold most of the translation back until the segment ends ("degenerate simultaneous policy"). Systems also differ in hypothesis length, word order, emission bursts and start-up behaviour, and segments contain silences and pauses.

The task is to design a short-form latency metric that orders systems the same way as their **true latency** (how long, on average, a listener waits for each piece of source information), together with a per-system test that says whether a system follows a degenerate policy.

A metric is a per-system function: it sees one system's log on one test set and returns a latency value and a degenerate flag. It never sees the source-word timings, the alignments, the true latency or any other system.
