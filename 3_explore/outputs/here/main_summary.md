# HERE Dataset Main Summary

## Inputs And Predicted Variables

- Recommended input features:
- `segment_length`
- `road_length`
- `free_flow`
- `confidence`
- `functional_class`
- `road_length_m`
- `speed_limit_mph`

- Candidate predicted variables:
- `speed`: continuous
- `jam_factor`: continuous
- `congestion_ratio`: continuous
- `travel_time`: continuous

## Raw Time Granularity

- Raw timestamp range: 2026-03-14 21:29:06.443499 to 2026-04-10 11:24:10.197054
- Overall span: 637.92 hours
- Unique timestamps: 51
- Unique roads: 5259
- Median global snapshot spacing: 15.02 minutes
- Median timestamps per road: 1
- Max timestamps per road: 1

### Non-empty Time Bins

- `1-minute`: bins=51, avg_observations=206.16, max_observations=1472
- `5-minute`: bins=51, avg_observations=206.16, max_observations=1472
- `15-minute`: bins=51, avg_observations=206.16, max_observations=1472
- `1-hour`: bins=14, avg_observations=751.0, max_observations=3934

## Overview

- Traffic rows: 10514
- Geometry rows: 12387
- Speed-limit rows: 6264
- Duplicate traffic rows: 0
- Missing geometry joins: 0
- Missing speed-limit joins: 7913
- Missing speed-limit values after successful join: 1595

## Highest Missingness

- `speed_limit_mph`: 9508 nulls (90.43%)
- `confidence`: 3884 nulls (36.94%)
- `congestion_ratio`: 0 nulls (0.0%)
- `day_name`: 0 nulls (0.0%)
- `free_flow`: 0 nulls (0.0%)
- `functional_class`: 0 nulls (0.0%)
- `hour`: 0 nulls (0.0%)
- `jam_factor`: 0 nulls (0.0%)
- `road_id`: 0 nulls (0.0%)
- `road_length`: 0 nulls (0.0%)

## Invalid Or Impossible Values

- `negative_speed`: 0
- `negative_free_flow`: 0
- `negative_travel_time`: 0
- `non_positive_segment_length`: 0
- `jam_factor_out_of_range`: 0
- `confidence_out_of_range`: 0

## Highest Standard Deviation Features

- `road_length`: std_dev=2029.334
- `road_length_m`: std_dev=1342.812
- `segment_length`: std_dev=763.817
- `travel_time`: std_dev=101.811
- `speed_limit_mph`: std_dev=12.430
- `hour`: std_dev=9.456
- `free_flow`: std_dev=6.624
- `speed`: std_dev=6.427

## Highest Coefficient Of Variation Features

- `segment_length`: cv=1.637
- `travel_time`: cv=1.527
- `road_length`: cv=1.386
- `road_length_m`: cv=1.065
- `jam_factor`: cv=0.931
- `hour`: cv=0.741
- `speed`: cv=0.629
- `congestion_ratio`: cv=0.525

## Highest Outlier Counts

- Total outlier values across numeric columns: 3280
- `confidence`: 926 outliers (13.97%)
- `travel_time`: 736 outliers (7.0%)
- `segment_length`: 719 outliers (6.84%)
- `road_length`: 454 outliers (4.32%)
- `road_length_m`: 423 outliers (4.02%)
- `congestion_ratio`: 16 outliers (0.15%)
- `speed`: 6 outliers (0.06%)
- `free_flow`: 0 outliers (0.0%)

## Day Coverage

- `Friday`: observations=5711
- `Thursday`: observations=3934
- `Saturday`: observations=869
