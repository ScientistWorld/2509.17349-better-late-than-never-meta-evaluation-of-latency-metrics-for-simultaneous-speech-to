# Scientist Constraints

## Data

The scientist must use the provided synthetic SimulST dataset in `data/synthetic_shortform/` and `data/synthetic_longform/`. No external datasets or additional data should be used.

## Evaluation Protocol

The scientist must use the pairwise accuracy evaluation defined in `eval/evaluate.py`. Evaluation must compare metric rankings (YAAL, AL, LAAL, DAL, AP, ATD) against the user-experience ground truth metric.

## Metrics

The scientist may implement new latency metrics or improve existing ones (YAAL, AL, LAAL, DAL, AP, ATD). The evaluation must use the same ground truth (user_experience) and the same synthetic system data to ensure fair comparison.

## Compliance Checklist
- [ ] Using the provided synthetic dataset (no external data)
- [ ] Evaluation uses pairwise accuracy against user_experience ground truth
- [ ] Comparing latency metrics on the same synthetic system data
