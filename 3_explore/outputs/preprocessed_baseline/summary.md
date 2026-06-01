# Overall Node-Level Baseline Summary

This file summarizes the revised Explore baseline after aligning it with the final training objective.
The old edge-level baseline has been replaced with node-level congestion classification.

| Task | Model | Accuracy | Macro F1 | Weighted F1 |
|---|---:|---:|---:|---:|
| binary_all_features | logistic_regression | 1.0000 | 1.0000 | 1.0000 |
| binary_all_features | random_forest | 1.0000 | 1.0000 | 1.0000 |
| binary_no_here | logistic_regression | 0.7200 | 0.5625 | 0.7620 |
| binary_no_here | random_forest | 0.8600 | 0.4624 | 0.8138 |
| multiclass_all_features | random_forest | 1.0000 | 1.0000 | 1.0000 |
| multiclass_all_features | logistic_regression | 0.8600 | 0.6940 | 0.8742 |
| multiclass_no_here | logistic_regression | 0.4200 | 0.3545 | 0.4513 |
| multiclass_no_here | random_forest | 0.6600 | 0.3004 | 0.5842 |
