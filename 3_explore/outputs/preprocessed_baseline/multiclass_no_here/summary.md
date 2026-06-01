# Node-Level Preprocessed Baseline: multiclass_no_here

## Purpose

- This baseline is aligned with the final training task: node-level congestion classification.
- Each row represents one Houston intersection vertex, not one edge.
- Labels are derived from denormalized `here_avg_jam_factor`, matching the training scripts.
- The models are non-graph ML baselines, so they do not use message passing or neighborhood aggregation.

## Task Setup

- Task mode: `multiclass`
- HERE features dropped: `True`
- Number of vertices: 200
- Number of input features: 30
- Stratified split used: `True`
- Raw HERE jam factor range: 0.000 to 9.500

## Label Distribution

- 0 `free_flow`: 139 (69.5%)
- 1 `congested`: 56 (28.0%)
- 2 `stopping`: 5 (2.5%)

## Models Compared

- Logistic Regression
- Random Forest

## Test Metrics

### logistic_regression

- Accuracy: 0.42
- Macro F1: 0.3545
- Weighted F1: 0.4513

### random_forest

- Accuracy: 0.66
- Macro F1: 0.3004
- Weighted F1: 0.5842

## Best Model

- Selected best model by Macro F1: `logistic_regression`

## Notes

- The `no_here` variants are the leakage-controlled baselines because the label itself comes from HERE jam factor.
- Prediction files include node metadata, true labels, predicted labels, and a misclassification flag.
