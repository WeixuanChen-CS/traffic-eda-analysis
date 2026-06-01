# TomTom Dataset Main Summary

## Inputs And Predicted Variables

- Recommended input features:
- `location_type`
- `avg_congestion`
- `max_congestion`
- `congestion_std`
- `avg_speed`
- `avg_confidence`

- Candidate predicted variables:
- `speed_mph`: continuous
- `congestion_percent`: continuous
- `free_flow_mph`: continuous

## Raw Time Granularity

- Raw timestamp range: 2026-04-29 19:55:31 to 2026-05-03 05:00:03
- Overall span: 81.08 hours
- Unique timestamps: 331
- Unique locations: 95
- Median global snapshot spacing: 1.00 seconds
- Median within-location spacing: 1.00 hours
- Median timestamps per location: 77
- Max timestamps per location: 77

### Non-empty Time Bins

- `1-minute`: bins=77, avg_observations=94.99, max_observations=95
- `5-minute`: bins=77, avg_observations=94.99, max_observations=95
- `15-minute`: bins=77, avg_observations=94.99, max_observations=95
- `1-hour`: bins=74, avg_observations=98.84, max_observations=190

## Overview

- Intersection rows: 100
- Edge rows: 237
- Traffic rows: 7314
- Heatmap rows: 95
- Duplicate traffic rows: 0
- Missing intersection joins: 0
- Missing heatmap joins: 0

## Highest Missingness

- `avg_confidence`: 0 nulls (0.0%)
- `avg_congestion`: 0 nulls (0.0%)
- `avg_speed`: 0 nulls (0.0%)
- `collection_timestamp`: 0 nulls (0.0%)
- `confidence`: 0 nulls (0.0%)
- `congestion_percent`: 0 nulls (0.0%)
- `congestion_std`: 0 nulls (0.0%)
- `date`: 0 nulls (0.0%)
- `day_name`: 0 nulls (0.0%)
- `day_of_week`: 0 nulls (0.0%)

## Invalid Or Impossible Values

- `negative_speed_mph`: 0
- `negative_free_flow_mph`: 0
- `congestion_percent_out_of_range`: 0
- `confidence_out_of_range`: 0
- `latitude_out_of_range`: 0
- `longitude_out_of_range`: 0

## Highest Standard Deviation Features

- `unix_timestamp`: std_dev=86161.570
- `index`: std_dev=28.873
- `max_congestion`: std_dev=16.212
- `minute`: std_dev=12.201
- `congestion_percent`: std_dev=11.994
- `speed_mph`: std_dev=11.056
- `free_flow_mph`: std_dev=10.861
- `avg_speed`: std_dev=10.573

## Highest Coefficient Of Variation Features

- `minute`: cv=3.834
- `congestion_percent`: cv=2.136
- `avg_congestion`: cv=1.083
- `hour`: cv=0.692
- `congestion_std`: cv=0.637
- `snapshot_hour`: cv=0.601
- `index`: cv=0.586
- `max_congestion`: cv=0.489

## Highest Outlier Counts

- Total outlier values across numeric columns: 4970
- `congestion_percent`: 1677 outliers (22.93%)
- `avg_confidence`: 1001 outliers (13.69%)
- `minute`: 475 outliers (6.49%)
- `avg_congestion`: 385 outliers (5.26%)
- `confidence`: 362 outliers (4.95%)
- `max_congestion`: 308 outliers (4.21%)
- `avg_speed`: 231 outliers (3.16%)
- `congestion_std`: 231 outliers (3.16%)

## Day Coverage

- `Saturday`: observations=2375
- `Friday`: observations=2374
- `Thursday`: observations=1425
- `Sunday`: observations=665
- `Wednesday`: observations=475
