# Preprocessed Graph Main Summary

## Inputs And Predicted Variable

- Input feature groups:
- TomTom spatial and demographic node features
- TomTom POI and location-type indicators
- HERE enrichment features such as nearby road count, avg speed, and avg jam factor

- Predicted variable: `congestion_label`
- Variable type: discrete

## Overview

- Node rows: 200
- Node feature count: 48
- Edge rows: 1539
- Label classes present: 4
- Average degree: 15.39
- Disconnected nodes: 13
- Nodes with HERE coverage: 177 (88.5%)

## Network Analytics

- Connected components: 22
- Largest component size: 143 (71.5%)
- Isolated nodes: 13
- Median node degree: 14.0
- Max node degree: 50

### Largest Components

- `component_0`: size=143, edge_volume=1484
- `component_9`: size=17, edge_volume=28
- `component_7`: size=8, edge_volume=9
- `component_13`: size=4, edge_volume=3
- `component_11`: size=4, edge_volume=6

### Hub Neighborhoods

- `Westheimer & Montrose` (avenue_intersection): degree=50, neighbor_avg_degree=32.88, dominant_neighbor_label=heavy
- `St. Thomas University` (university): degree=50, neighbor_avg_degree=32.68, dominant_neighbor_label=heavy
- `University of St. Thomas` (university): degree=50, neighbor_avg_degree=32.68, dominant_neighbor_label=heavy
- `Westheimer & Kirby` (avenue_intersection): degree=48, neighbor_avg_degree=33.08, dominant_neighbor_label=heavy
- `Kirby & North` (avenue_intersection): degree=45, neighbor_avg_degree=33.33, dominant_neighbor_label=heavy

## Label Distribution

- `free_flow`: 74
- `moderate`: 719
- `heavy`: 588
- `severe`: 158

## Highest Standard Deviation Features

- `avenue_intersection`: std_dev=0.459
- `here_peak_avg_speed_limit_mph`: std_dev=0.410
- `highway_interchange`: std_dev=0.401
- `here_peak_avg_free_flow_mph`: std_dev=0.373
- `here_peak_avg_jam_factor`: std_dev=0.306
- `walkability_score`: std_dev=0.305
- `high_school`: std_dev=0.301
- `business_density`: std_dev=0.295
- `commercial_percentage`: std_dev=0.295
- `transit_access_score`: std_dev=0.286
