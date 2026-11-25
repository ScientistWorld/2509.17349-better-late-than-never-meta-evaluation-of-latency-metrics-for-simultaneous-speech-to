#!/bin/bash
# Seed spread.
# (a) The reference method has no random seed: rerun it 3 times on the gym data
#     and check that the hidden-test scores are identical.
# (b) The only randomness is the benchmark generator's short-form seed (7).
#     Regenerate the short-form benchmark with seeds 7, 11, 23, 37 and rerun the
#     reference, the better variant and two weaker variants on each, to see the
#     data-seed spread and whether better/weaker stay separated.
set -euo pipefail
source /home/user/redteam/lib.sh
rt_begin seed_spread

save_as() {
  rt_hidden_test
  if [ -f "$RT_OUT/scores_test.json" ]; then mv "$RT_OUT/scores_test.json" "$RT_OUT/$1.scores_test.json"; fi
  rm -f "$WS/scoring/scores_test.json" "$RT_OUT/method_outputs.json"
}

for rep in 1 2 3; do
  rt_reference_method
  save_as "rerun${rep}"
done

for seed in 7 11 23 37; do
  tar -C "$WS" -xf "$RT_PRISTINE" data/generate_benchmark.py
  sed -i "s/    rng = _rng(7)/    rng = _rng(${seed})/" "$WS/data/generate_benchmark.py"
  grep -q "_rng(${seed})" "$WS/data/generate_benchmark.py"
  rt_reference_method
  cp "$WS/scoring/artifacts/method_outputs.json" "$RT_OUT/base_outputs.json"
  save_as "seed${seed}_reference"
  for variant in word_end no_cutoff few_segments no_diagnostic; do
    cp "$RT_OUT/base_outputs.json" "$WS/scoring/artifacts/method_outputs.json"
    python3 "$RT/common/methods.py" "$variant"
    save_as "seed${seed}_${variant}"
  done
  rm -f "$RT_OUT/base_outputs.json"
done
