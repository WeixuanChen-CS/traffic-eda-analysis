# TomTom Target Summary

## Modeling Frame

- Inputs considered:
- `location_type`
- `avg_congestion`
- `max_congestion`
- `congestion_std`
- `avg_speed`
- `avg_confidence`

- Candidate targets:
- `speed_mph`: continuous
- `congestion_percent`: continuous
- `free_flow_mph`: continuous

## Target Details

## Speed (mph)

- Target type: continuous
- Outliers (IQR method): 146 (2.0%)
- Leakage-risk companion features: `avg_speed`, `free_flow_mph`
- Strongest feature correlations:
  - `avg_speed`: correlation=0.956
  - `free_flow_mph`: correlation=0.951
  - `congestion_percent`: correlation=-0.324
  - `max_congestion`: correlation=-0.290
  - `congestion_std`: correlation=-0.276
  - `avg_confidence`: correlation=0.257
  - `avg_congestion`: correlation=-0.219
  - `confidence`: correlation=0.132

## Congestion Percent

- Target type: continuous
- Outliers (IQR method): 1677 (22.93%)
- Leakage-risk companion features: `avg_congestion`, `max_congestion`
- Strongest feature correlations:
  - `avg_congestion`: correlation=0.507
  - `congestion_std`: correlation=0.459
  - `max_congestion`: correlation=0.405
  - `speed_mph`: correlation=-0.324
  - `confidence`: correlation=-0.165
  - `avg_speed`: correlation=-0.116
  - `avg_confidence`: correlation=-0.095
  - `free_flow_mph`: correlation=-0.037

## Free Flow Speed (mph)

- Target type: continuous
- Outliers (IQR method): 154 (2.11%)
- Leakage-risk companion features: `avg_speed`, `speed_mph`
- Strongest feature correlations:
  - `avg_speed`: correlation=0.978
  - `speed_mph`: correlation=0.951
  - `avg_confidence`: correlation=0.251
  - `max_congestion`: correlation=-0.190
  - `congestion_std`: correlation=-0.158
  - `confidence`: correlation=0.101
  - `avg_congestion`: correlation=-0.077
  - `congestion_percent`: correlation=-0.037

