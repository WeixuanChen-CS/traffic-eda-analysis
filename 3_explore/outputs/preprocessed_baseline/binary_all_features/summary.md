# Node-Level Preprocessed Baseline: binary_all_features

## Purpose

- This baseline is aligned with the final training task: node-level congestion classification.
- Each row represents one Houston intersection vertex, not one edge.
- Labels are derived from denormalized `here_avg_jam_factor`, matching the training scripts.
- The models are non-graph ML baselines, so they do not use message passing or neighborhood aggregation.

## Task Setup

- Task mode: `binary`
- HERE features dropped: `False`
- Number of vertices: 200
- Number of input features: 48
- Stratified split used: `True`
- Raw HERE jam factor range: 0.000 to 9.500

## Label Distribution

- 0 `free_flow`: 23 (11.5%)
- 1 `congested`: 177 (88.5%)

## Models Compared

- Logistic Regression
- Random Forest

## Test Metrics

### logistic_regression

- Accuracy: 1.0
- Macro F1: 1.0
- Weighted F1: 1.0

### random_forest

- Accuracy: 1.0
- Macro F1: 1.0
- Weighted F1: 1.0

## Best Model

- Selected best model by Macro F1: `logistic_regression`

## Notes

- The `no_here` variants are the leakage-controlled baselines because the label itself comes from HERE jam factor.
- Prediction files include node metadata, true labels, predicted labels, and a misclassification flag.
