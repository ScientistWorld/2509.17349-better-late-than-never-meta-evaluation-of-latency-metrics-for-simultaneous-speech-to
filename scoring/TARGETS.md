# Evaluation Targets

Every target below is an entry in `scoring/scores_test.json` / `scores_train.json`.

## shortform_all_systems — primary

- `pairwise_accuracy`, higher is better. Reference (YAAL, hidden test): see `scoring/scores_test.json`. Success: above every evaluator baseline (AL, LAAL, DAL, AP) by a wide margin, as in the paper's Table 3 (0.98 vs 0.57-0.73); a better method scores above the reference.
- `degenerate_f1`, higher is better. Success: the degenerate-policy test finds the held-back-translation systems while leaving normal high-latency systems unflagged.

## shortform_normal_systems — constraint

- `pairwise_accuracy`, higher is better. Success: at least as high as the reference and as LAAL (the paper finds LAAL tied with YAAL here, AL/DAL slightly lower, AP clearly lower). A method that gains on the all-systems experiment by losing accuracy among normal systems does not satisfy the paper's claim.
