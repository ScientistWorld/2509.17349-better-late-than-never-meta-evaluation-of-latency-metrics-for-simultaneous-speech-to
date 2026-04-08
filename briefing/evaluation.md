# Evaluation

The paper evaluates latency metrics by pairwise ranking accuracy against true latency.

## True Latency

For each target word, true latency is the emission time minus the end time of the aligned source word. In short form, only words emitted before the segment ends are included. In long form, words emitted after a segment boundary but before the end of the recording are still valid and should be counted.

## Main Metric

Pairwise accuracy compares two systems at a time. For systems A and B:

- compute the difference in true latency
- compute the difference in the automatic metric
- count the comparison as correct if both differences have the same sign

Accuracy is the fraction of correct system pairs.

## Evaluation Regimes

- Short form, all systems: includes degenerate policies and tests whether a metric resists tail-word bias.
- Short form, filtered: removes systems flagged by the degeneracy diagnostic and checks whether the older metrics recover.
- Long form with resegmentation: evaluates long-form metrics after mapping the hypothesis stream back to reference segments.

## Benchmark in This Workspace

The original IWSLT system logs are not bundled here, so the packaged benchmark is synthetic but exact:

- source-word end times are known by construction
- target/source alignment is one-to-one
- short-form systems include deliberately degenerate policies
- long-form systems include cross-segment spillover that requires resegmentation

This keeps the paper's evaluation logic intact while avoiding unavailable external data.
