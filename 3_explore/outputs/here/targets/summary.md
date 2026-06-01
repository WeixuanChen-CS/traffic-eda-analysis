# HERE Target Summary

## Modeling Frame

- Inputs considered:
- `segment_length`
- `road_length`
- `free_flow`
- `confidence`
- `speed_limit_mph`
- `road_length_m`
- `functional_class`

- Candidate targets:
- `speed`: continuous
- `jam_factor`: continuous
- `congestion_ratio`: continuous
- `travel_time`: continuous

## Target Details

## Speed (m/s)

- Target type: continuous
- Outliers (IQR method): 6 (0.06%)
- Leakage-risk companion features: `congestion_ratio`, `travel_time`
- Strongest feature correlations:
  - `congestion_ratio`: correlation=0.759
  - `free_flow`: correlation=0.477
  - `travel_time`: correlation=-0.329
  - `segment_length`: correlation=0.236
  - `road_length`: correlation=0.226
  - `confidence`: correlation=0.115
  - `speed_limit_mph`: correlation=-0.036
  - `road_length_m`: correlation=0.034

## Jam Factor

- Target type: continuous
- Outliers (IQR method): 0 (0.0%)
- Leakage-risk companion features: `congestion_ratio`, `speed`
- Strongest feature correlations:
  - `congestion_ratio`: correlation=-0.931
  - `speed`: correlation=-0.669
  - `travel_time`: correlation=0.447
  - `free_flow`: correlation=0.208
  - `road_length`: correlation=-0.060
  - `speed_limit_mph`: correlation=0.059
  - `segment_length`: correlation=-0.048
  - `road_length_m`: correlation=-0.034

## Congestion Ratio

- Target type: continuous
- Outliers (IQR method): 16 (0.15%)
- Leakage-risk companion features: `speed`, `travel_time`
- Strongest feature correlations:
  - `speed`: correlation=0.759
  - `travel_time`: correlation=-0.430
  - `free_flow`: correlation=-0.120
  - `segment_length`: correlation=0.061
  - `speed_limit_mph`: correlation=-0.058
  - `confidence`: correlation=-0.042
  - `road_length`: correlation=0.040
  - `road_length_m`: correlation=0.038

## Travel Time

- Target type: continuous
- Outliers (IQR method): 736 (7.0%)
- Leakage-risk companion features: `speed`, `congestion_ratio`
- Strongest feature correlations:
  - `segment_length`: correlation=0.469
  - `congestion_ratio`: correlation=-0.430
  - `speed`: correlation=-0.329
  - `road_length`: correlation=0.262
  - `free_flow`: correlation=0.032
  - `road_length_m`: correlation=-0.022
  - `speed_limit_mph`: correlation=0.020
  - `confidence`: correlation=0.011

