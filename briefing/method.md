# Method

The paper contributes three pieces:

## YAAL

YAAL modifies average lagging by changing the cutoff. Instead of including the first token emitted at or after the end of the segment, it only counts tokens emitted strictly before the segment ends. This removes bias from short-form tail words.

## Degeneracy Diagnostic

The paper compares:

- the observed fraction of words emitted before the segment ends
- the expected fraction implied by YAAL

If the gap exceeds 20 percentage points, the policy is treated as degenerate.

## SOFTSEGMENTER and LongYAAL

For long-form evaluation, the paper first resegments the continuous hypothesis stream to reference segments using soft word alignment:

- lowercase and tokenize reference and hypothesis
- align with dynamic programming
- score word pairs by character-set Jaccard similarity
- forbid punctuation/non-punctuation matches
- forbid aligning hypothesis words to future reference segments

LongYAAL then applies YAAL's logic in the long-form setting: it keeps words emitted before the end of the recording, including words that spill past local segment boundaries.
