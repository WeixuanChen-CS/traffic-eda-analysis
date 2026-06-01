# Node-Level Misclassification Summary

This file summarizes prediction errors from the revised node-level baseline.
The analysis is node-level because the final training objective is intersection-level congestion classification.
The script prioritizes `no_here` prediction files because they are leakage-controlled.

## binary_no_here_logistic_regression

- Total evaluated nodes: 50
- Misclassified nodes: 14
- Misclassified percentage: 28.0%

### Most Frequent Misclassification Pairs

- `congested -> free_flow`: 11
- `free_flow -> congested`: 3

### Node Types with Most Misclassifications

- `highway_interchange`: 7 / 10 nodes misclassified (70.0%)
- `university`: 2 / 2 nodes misclassified (100.0%)
- `avenue_intersection`: 2 / 19 nodes misclassified (10.5%)
- `airport`: 1 / 2 nodes misclassified (50.0%)
- `park`: 1 / 3 nodes misclassified (33.3%)
- `mall`: 1 / 4 nodes misclassified (25.0%)
- `college`: 0 / 1 nodes misclassified (0.0%)
- `high_school`: 0 / 3 nodes misclassified (0.0%)
- `hospital`: 0 / 1 nodes misclassified (0.0%)
- `stadium`: 0 / 2 nodes misclassified (0.0%)

### Example Misclassified Nodes

- `IAH Airport`: true `congested`, predicted `free_flow`
- `I-10 & Gessner`: true `congested`, predicted `free_flow`
- `Market Street`: true `free_flow`, predicted `congested`
- `University of St. Thomas`: true `congested`, predicted `free_flow`
- `Memorial Park`: true `free_flow`, predicted `congested`
- `I-45 & NASA Road 1`: true `congested`, predicted `free_flow`
- `I-45 & Beltway 8 North`: true `congested`, predicted `free_flow`
- `St. Thomas University`: true `congested`, predicted `free_flow`
- `I-69 & SH-99`: true `congested`, predicted `free_flow`
- `Westheimer & Fondren`: true `free_flow`, predicted `congested`

## binary_no_here_random_forest

- Total evaluated nodes: 50
- Misclassified nodes: 7
- Misclassified percentage: 14.0%

### Most Frequent Misclassification Pairs

- `free_flow -> congested`: 6
- `congested -> free_flow`: 1

### Node Types with Most Misclassifications

- `highway_interchange`: 2 / 10 nodes misclassified (20.0%)
- `venue`: 1 / 1 nodes misclassified (100.0%)
- `airport`: 1 / 2 nodes misclassified (50.0%)
- `park`: 1 / 3 nodes misclassified (33.3%)
- `mall`: 1 / 4 nodes misclassified (25.0%)
- `avenue_intersection`: 1 / 19 nodes misclassified (5.3%)
- `college`: 0 / 1 nodes misclassified (0.0%)
- `high_school`: 0 / 3 nodes misclassified (0.0%)
- `hospital`: 0 / 1 nodes misclassified (0.0%)
- `stadium`: 0 / 2 nodes misclassified (0.0%)

### Example Misclassified Nodes

- `Cynthia Woods Pavilion`: true `free_flow`, predicted `congested`
- `Market Street`: true `free_flow`, predicted `congested`
- `Memorial Park`: true `free_flow`, predicted `congested`
- `US-290 & Jones Road`: true `free_flow`, predicted `congested`
- `I-45 & NASA Road 1`: true `congested`, predicted `free_flow`
- `Westheimer & Fondren`: true `free_flow`, predicted `congested`
- `Ellington Airport`: true `free_flow`, predicted `congested`

## multiclass_no_here_logistic_regression

- Total evaluated nodes: 50
- Misclassified nodes: 29
- Misclassified percentage: 58.0%

### Most Frequent Misclassification Pairs

- `free_flow -> congested`: 16
- `congested -> free_flow`: 8
- `free_flow -> stopping`: 3
- `congested -> stopping`: 2

### Node Types with Most Misclassifications

- `highway_interchange`: 9 / 13 nodes misclassified (69.2%)
- `avenue_intersection`: 8 / 11 nodes misclassified (72.7%)
- `hospital`: 4 / 6 nodes misclassified (66.7%)
- `high_school`: 2 / 3 nodes misclassified (66.7%)
- `park`: 2 / 4 nodes misclassified (50.0%)
- `transit`: 2 / 5 nodes misclassified (40.0%)
- `college`: 1 / 1 nodes misclassified (100.0%)
- `venue`: 1 / 2 nodes misclassified (50.0%)
- `airport`: 0 / 1 nodes misclassified (0.0%)
- `stadium`: 0 / 1 nodes misclassified (0.0%)

### Example Misclassified Nodes

- `Strake Jesuit`: true `free_flow`, predicted `congested`
- `St. Luke's`: true `free_flow`, predicted `congested`
- `Allen Parkway & Taft`: true `free_flow`, predicted `congested`
- `Bellaire & Wilcrest`: true `free_flow`, predicted `congested`
- `US-290 & Hollister`: true `congested`, predicted `free_flow`
- `Richmond & Dairy Ashford`: true `free_flow`, predicted `congested`
- `US-290 & Fairbanks N Houston`: true `congested`, predicted `free_flow`
- `Richmond & Kirkwood`: true `free_flow`, predicted `congested`
- `Westheimer & Wilcrest`: true `free_flow`, predicted `congested`
- `Southwest Freeway Transit`: true `congested`, predicted `stopping`

## multiclass_no_here_random_forest

- Total evaluated nodes: 50
- Misclassified nodes: 17
- Misclassified percentage: 34.0%

### Most Frequent Misclassification Pairs

- `congested -> free_flow`: 13
- `free_flow -> congested`: 3
- `stopping -> free_flow`: 1

### Node Types with Most Misclassifications

- `highway_interchange`: 6 / 13 nodes misclassified (46.2%)
- `avenue_intersection`: 5 / 11 nodes misclassified (45.5%)
- `transit`: 2 / 5 nodes misclassified (40.0%)
- `hospital`: 2 / 6 nodes misclassified (33.3%)
- `high_school`: 1 / 3 nodes misclassified (33.3%)
- `park`: 1 / 4 nodes misclassified (25.0%)
- `airport`: 0 / 1 nodes misclassified (0.0%)
- `college`: 0 / 1 nodes misclassified (0.0%)
- `stadium`: 0 / 1 nodes misclassified (0.0%)
- `university`: 0 / 3 nodes misclassified (0.0%)

### Example Misclassified Nodes

- `Eastwood Transit Center`: true `stopping`, predicted `free_flow`
- `Allen Parkway & Taft`: true `free_flow`, predicted `congested`
- `Bellaire & Wilcrest`: true `free_flow`, predicted `congested`
- `US-290 & Hollister`: true `congested`, predicted `free_flow`
- `US-290 & Fairbanks N Houston`: true `congested`, predicted `free_flow`
- `Richmond & Kirkwood`: true `free_flow`, predicted `congested`
- `Southwest Freeway Transit`: true `congested`, predicted `free_flow`
- `Bear Creek Park`: true `congested`, predicted `free_flow`
- `Memorial High School`: true `congested`, predicted `free_flow`
- `Richmond & SH-6`: true `congested`, predicted `free_flow`

