# Method (reference: `method/yaal/latency_metric.py`)

The reference method is the paper's short-form recommendation, computed by the official OmniSTEval code (`omnisteval.scoring.evaluate_instances`, word level, computation-unaware delays).

## YAAL (Sec. 3.1.1)

LAAL-style lagging behind an ideal policy that spreads max(|Y|, |Y^R|) words uniformly over the segment, d*_i = (i-1)|X| / max(|Y|, |Y^R|), but with a new cutoff tau_YAAL = max{i : d_i < |X|}: only words emitted strictly before the end of the segment count, so tail words emitted at the segment end are excluded. Segments whose first word is already a tail word are skipped; the system value is the mean over segments.

## Degenerate simultaneous policy test (Sec. 5, Eqs. 10-11)

- W_actual: fraction of all words emitted strictly before their segment ends.
- W_expected: sum_s max(0, |X_s| - YAAL_s) / sum_s |X_s|, the fraction a normal system with this latency would emit simultaneously.
- Flag the system as degenerate when |W_expected - W_actual| > 20 percentage points.

## Not scored here

SoftSegmenter and LongYAAL (long-form, Sec. 3.1.3-3.1.4) are part of OmniSTEval but have no scored experiment in this gym.
