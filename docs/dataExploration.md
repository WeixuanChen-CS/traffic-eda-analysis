# Data Exploration

This document summarizes the exploratory analysis work for the HERE, TomTom, and preprocessed graph outputs used in the project. The current exploration reflects the updated data collection outputs, revised TomTom time coverage, updated target summaries, and the revised node-level baseline and misclassification analysis.

## Current Implemented Exploration Outputs

### HERE Main Outputs

- `missingness_heatmap.png`
- `correlation_matrix.png`
- `speed_limit_distribution.png`
- `functional_class_distribution.png`
- `hourly_observations_distribution.png`
- `hourly_traffic_trends.png`
- `raw_time_bucket_coverage.png`
- `main_summary.md`

### HERE Target Outputs

- `combined_target_distributions.png`
- `combined_top_correlations.png`
- `target_boxplots.png`
- `summary.md`

### TomTom Main Outputs

- `missingness_heatmap.png`
- `correlation_matrix.png`
- `location_type_distribution.png`
- `zip_area_type_distribution.png`
- `hourly_observations_distribution.png`
- `hourly_traffic_trends.png`
- `raw_time_bucket_coverage.png`
- `main_summary.md`

### TomTom Target Outputs

- `combined_target_distributions.png`
- `combined_top_correlations.png`
- `target_boxplots.png`
- `summary.md`

### Preprocessed Graph Outputs

- `correlation_matrix.png`
- `component_size_distribution.png`
- `degree_distribution.png`
- `feature_boxplots_by_label.png`
- `here_enrichment_coverage.png`
- `label_distribution.png`
- `spatial_here_enrichment.png`
- `top_hubs.png`
- `main_summary.md`

### Preprocessed Baseline Outputs

The original edge-level baseline has been replaced with a node-level baseline that aligns with the final training objective.

- `summary.md`
- `overall_metrics.csv`
- `binary_all_features/`
- `binary_no_here/`
- `multiclass_all_features/`
- `multiclass_no_here/`

Each task folder includes model predictions, classification reports, confusion matrices, and a local summary file.

### Preprocessed Misclassification Outputs

The misclassification analysis is now node-level and focuses on the leakage-controlled no-HERE prediction files.

- `summary.md`
- `*_misclassified_nodes.csv`
- `*_misclassification_pairs.csv`
- `*_node_type_errors.csv`
- `*_confusion_matrix_counts.png`
- `*_confusion_matrix_normalized.png`
- `*_top_misclassification_pairs.png`
- `*_node_type_errors.png`
- `*_spatial_errors.png`

---

## Candidate Targets

### HERE Potential Targets

- `speed`: observed traffic speed for a road segment at a given timestamp.
- `jam_factor`: congestion severity score on a 0 to 10 scale.
- `congestion_ratio`: ratio comparing current speed to free-flow speed.
- `travel_time`: estimated time needed to traverse the segment.

### TomTom Potential Targets

- `speed_mph`: observed vehicle speed at a TomTom location in miles per hour.
- `congestion_percent`: percent congestion relative to free-flow conditions.
- `free_flow_mph`: expected speed under normal uncongested conditions.

### Preprocessed Graph Target

The preprocessing output contains original edge-level labels for graph inspection. However, the revised Explore baseline is aligned with the final training task and derives node-level congestion labels from denormalized `here_avg_jam_factor`.

The node-level tasks are:

- Binary:
  - `free_flow`
  - `congested`

- Multiclass:
  - `free_flow`
  - `congested`
  - `stopping`

---

## Data Quality Issues

### HERE Data

- Geometry joins cover all current HERE traffic rows, so `road_name`, `functional_class`, and `road_length_m` are available after merging.
- Speed-limit coverage remains limited. Many traffic `road_id` values do not appear in the speed-limit table, so `speed_limit_mph` is still mostly null.
- In the updated output, `speed_limit_mph` has 9,508 missing values, or 90.43% of merged HERE records.
- `confidence` also has noticeable missingness: 3,884 missing values, or 36.94%.
- No duplicate traffic rows were found.
- No impossible negative values were found for `speed`, `free_flow`, or `travel_time`.
- No out-of-range values were found for `jam_factor` or `confidence`.

### TomTom Data

- The updated TomTom output is cleaner than the earlier one used in the first draft.
- Current TomTom joins from traffic to intersections and heatmap summaries are complete.
- No duplicate traffic rows were found.
- No impossible values were found for `speed_mph`, `free_flow_mph`, `congestion_percent`, `confidence`, latitude, or longitude.
- In the selected fields used by the revised EDA, missingness is not the main issue anymore.
- The current TomTom traffic output contains 7,314 traffic rows, 95 unique locations, and 331 unique timestamps.
- The timestamp range is from `2026-04-29 19:55:31` to `2026-05-03 05:00:03`, covering about 81.08 hours.
- Day coverage includes Wednesday, Thursday, Friday, Saturday, and Sunday.
- `congestion_percent` remains highly variable and outlier-heavy.

### Preprocessed Graph

- The graph representation uses TomTom intersections as nodes and TomTom network links as edges.
- HERE traffic aggregates are appended as enrichment features.
- The current graph has 200 nodes, 1,539 edges, and 48 node features.
- The graph has 22 connected components.
- The largest connected component contains 143 nodes, or 71.5% of the graph.
- There are 13 isolated nodes.
- HERE enrichment coverage is available for 177 nodes, or 88.5%.
- The original preprocessing label distribution is edge-level because the label counts sum to 1,539, matching the number of edges.
- The revised Explore baseline does not use the original edge-level labels as the supervised target. It derives node-level labels from denormalized `here_avg_jam_factor` to match the final training objective.

---

## Main Findings

### HERE Global Findings

- The HERE traffic table contains 10,514 rows.
- The geometry table contains 12,387 rows.
- The speed-limit table contains 6,264 rows.
- The raw timestamp range is from `2026-03-14 21:29:06` to `2026-04-10 11:24:10`, covering about 637.92 hours.
- There are 51 unique timestamps and 5,259 unique roads.
- Geometry coverage is complete after joining.
- Speed-limit coverage remains incomplete, with `speed_limit_mph` missing in 90.43% of merged rows.
- `confidence` is missing in 36.94% of rows.
- The highest-variance fields include `road_length`, `road_length_m`, `segment_length`, and `travel_time`.
- The highest coefficient-of-variation fields include `segment_length`, `travel_time`, `road_length`, `road_length_m`, and `jam_factor`.
- Day coverage is uneven:
  - Friday: 5,711 observations
  - Thursday: 3,934 observations
  - Saturday: 869 observations

### HERE Target Findings

#### `speed`

- Target type: continuous.
- IQR outliers: 6, or 0.06%.
- Strongest correlations:
  - `congestion_ratio`: 0.759
  - `free_flow`: 0.477
  - `travel_time`: -0.329
  - `segment_length`: 0.236
  - `road_length`: 0.226

#### `jam_factor`

- Target type: continuous.
- IQR outliers: 0.
- Strongest correlations:
  - `congestion_ratio`: -0.931
  - `speed`: -0.669
  - `travel_time`: 0.447
  - `free_flow`: 0.208

#### `congestion_ratio`

- Target type: continuous.
- IQR outliers: 16, or 0.15%.
- Strongest correlations:
  - `speed`: 0.759
  - `travel_time`: -0.430
  - `free_flow`: -0.120

#### `travel_time`

- Target type: continuous.
- IQR outliers: 736, or 7.0%.
- Strongest correlations:
  - `segment_length`: 0.469
  - `congestion_ratio`: -0.430
  - `speed`: -0.329
  - `road_length`: 0.262

### TomTom Global Findings

- The TomTom intersection table contains 100 rows.
- The TomTom network edge table contains 237 rows.
- The TomTom traffic table contains 7,314 rows.
- The heatmap summary has 95 rows.
- There are 95 unique traffic locations and 331 unique timestamps.
- The timestamp range is from `2026-04-29 19:55:31` to `2026-05-03 05:00:03`, covering about 81.08 hours.
- Median within-location spacing is about one hour.
- Median timestamps per location is 77.
- Day coverage:
  - Saturday: 2,375 observations
  - Friday: 2,374 observations
  - Thursday: 1,425 observations
  - Sunday: 665 observations
  - Wednesday: 475 observations
- The selected fields in the updated TomTom output have no missing values among the main fields used in the revised EDA.
- `congestion_percent` has the highest coefficient of variation among the main traffic targets.
- `congestion_percent` is also the most outlier-heavy target.

### TomTom Target Findings

#### `speed_mph`

- Target type: continuous.
- IQR outliers: 146, or 2.0%.
- Strongest correlations:
  - `avg_speed`: 0.956
  - `free_flow_mph`: 0.951
  - `congestion_percent`: -0.324
  - `max_congestion`: -0.290
  - `congestion_std`: -0.276

#### `congestion_percent`

- Target type: continuous.
- IQR outliers: 1,677, or 22.93%.
- Strongest correlations:
  - `avg_congestion`: 0.507
  - `congestion_std`: 0.459
  - `max_congestion`: 0.405
  - `speed_mph`: -0.324
  - `confidence`: -0.165

#### `free_flow_mph`

- Target type: continuous.
- IQR outliers: 154, or 2.11%.
- Strongest correlations:
  - `avg_speed`: 0.978
  - `speed_mph`: 0.951
  - `avg_confidence`: 0.251
  - `max_congestion`: -0.190

### Preprocessed Graph Findings

- The graph uses TomTom intersections as nodes.
- TomTom network links are used as graph edges.
- HERE traffic aggregates are appended as enrichment features.
- The graph contains:
  - 200 nodes
  - 1,539 edges
  - 48 node features
- Average degree is 15.39.
- Connected components: 22.
- Largest component size: 143 nodes, or 71.5%.
- Isolated nodes: 13.
- Median node degree: 14.
- Max node degree: 50.
- Nodes with HERE coverage: 177, or 88.5%.

Top hub neighborhoods include:

- `Westheimer & Montrose`
- `St. Thomas University`
- `University of St. Thomas`
- `Westheimer & Kirby`
- `Kirby & North`

The original preprocessing label distribution is edge-level:

- `free_flow`: 74
- `moderate`: 719
- `heavy`: 588
- `severe`: 158

These counts sum to 1,539, matching the number of edges. This distribution is useful for inspecting preprocessing output, but it is not the target used by the revised Explore baseline.

---

## Revised Node-Level Baseline

The old edge-level baseline was replaced with a node-level baseline to align with the final training objective.

### Baseline Setup

- Each sample is one Houston intersection node.
- Input features come from `vertex_features.npy`.
- Labels are derived from denormalized `here_avg_jam_factor`.
- Logistic Regression and Random Forest are used as simple non-graph baselines.
- These models do not use graph message passing or neighborhood aggregation.

### Task Variants

Four baseline variants are evaluated:

- `binary_all_features`
- `binary_no_here`
- `multiclass_all_features`
- `multiclass_no_here`

The all-feature versions use all vertex features and are treated as sanity checks. The no-HERE versions remove HERE-derived features and are the main leakage-controlled baselines.

### Baseline Results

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

### Baseline Interpretation

- All-feature versions perform near perfectly, which confirms that HERE-derived features are highly predictive.
- However, all-feature results should not be treated as fair baselines because the target label is derived from HERE average jam factor.
- The no-HERE results are more meaningful because they reduce leakage risk.
- In binary no-HERE, Random Forest achieves higher accuracy, but Logistic Regression has higher macro-F1.
- In multiclass no-HERE, both models perform worse because congestion severity is harder to separate and the `stopping` class is rare.
- These results show that simple tabular models can capture some signal, but they are limited without HERE-derived features and graph context.

---

## Revised Node-Level Misclassification Analysis

The misclassification analysis was updated from edge-level error analysis to node-level error analysis.

### Misclassification Setup

- The script reads prediction files from the node-level baseline.
- It prioritizes `no_here` prediction files because they are leakage-controlled.
- It reports:
  - total misclassified nodes
  - most frequent true-label to predicted-label error pairs
  - node types with high error rates
  - examples of misclassified intersections
  - spatial error plots

### Misclassification Summary

| Task | Model | Evaluated Nodes | Misclassified Nodes | Most Frequent Error Type |
|---|---:|---:|---:|---|
| binary_no_here | logistic_regression | 50 | 14 (28.0%) | `congested -> free_flow` |
| binary_no_here | random_forest | 50 | 7 (14.0%) | `free_flow -> congested` |
| multiclass_no_here | logistic_regression | 50 | 29 (58.0%) | `free_flow -> congested` |
| multiclass_no_here | random_forest | 50 | 17 (34.0%) | `congested -> free_flow` |

### Key Misclassification Findings

- Binary classification is easier than multiclass congestion severity prediction.
- In binary no-HERE, Random Forest has fewer total errors, but this is partly due to majority-class bias.
- Logistic Regression has better macro-F1 in the binary no-HERE setting, meaning it is more balanced across classes.
- Multiclass prediction is harder because the `stopping` class is rare.
- Many errors occur around highway interchanges and major avenue intersections.
- These locations are structurally complex and may depend on nearby roads, connected intersections, and bottleneck effects.
- This supports the use of graph-aware models such as GCN and GraphSAGE.

---

## Data Quality Ideas

- Check high-null columns.
- Check duplicate rows.
- Check invalid or impossible values.
- Check join mismatches across related files.
- Track time coverage by day and hour.
- Check target distribution and imbalance.
- Check target outliers.
- Check strong feature-target correlations.
- Identify possible leakage-heavy companion features.
- Inspect graph degree distribution and connected components.
- Inspect HERE enrichment coverage.
- Compare boxplots by congestion label.

---

## Time-Series Behavior

- Average traffic change by hour.
- Day-level coverage.
- Repeated observations per road or location.
- Weekday vs weekend traffic, if coverage is large enough.
- Snapshot spacing and within-entity timestamp spacing.

---

## Feature Examination

- Missingness heatmaps.
- Full correlation matrices.
- Target distributions.
- Target boxplots.
- Top feature correlations by target.
- Functional class distribution for HERE.
- Location type distribution for TomTom.
- Speed-limit distribution where available.
- Graph degree distribution.
- HERE enrichment coverage.
- Graph feature boxplots by congestion label.
- Misclassification confusion matrices.
- Spatial error visualizations.