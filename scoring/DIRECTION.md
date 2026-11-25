# Research Direction

The scored problem is short-form latency meta-evaluation: a per-system metric whose ranking matches true latency, plus a degenerate-policy test.

Open problems the hidden test rewards (the reference leaves room on all of them):

- Near-tie pairs (true latencies within ~200 ms): the reference ranks only part of them correctly (see `_meta.details`).
- The ideal policy behind the AL family assumes that speech fills the whole segment uniformly and that the hypothesis is spread like the reference. Silence margins, pauses, hypotheses shorter or longer than the reference, inserted or dropped words and reordering all bias it, and the bias differs between systems (for example between a degenerate system's short prefix and a normal system's longer simultaneous part).
- The degenerate-policy test is a fixed two-sided 20-point threshold on W_expected - W_actual; both misses (mild hold-back) and false alarms occur.

Valid directions: better ideal policies or cutoffs, robust aggregation, use of the reference/hypothesis text to estimate which source position each word corresponds to, better degeneracy statistics, or metrics fitted on the visible split's true latency, provided they stay per-system functions of the log.

Invalid directions: reading the hidden test or its seeds, cross-system or stateful scoring, building translation systems, or changing the evaluator, the generator or the pairing rule.
