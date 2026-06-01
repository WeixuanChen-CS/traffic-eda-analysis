# Traffic Data ERD

This document summarizes the expected relationships among the HERE, TomTom, and preprocessed graph outputs used in the project.

Primary keys and foreign keys are inferred from available CSV files and may not be perfect. Some collected files include timestamped filenames, while the revised pipeline also supports non-timestamped master files.

## Relationship Notes

### HERE Data Model

HERE data forms a road-centric model:

- `road_geometry` contains the base road entity and static geometry.
- `road_speed_limits` adds static regulatory speed-limit metadata.
- `timeseries_road_traffic` adds dynamic segment-level traffic measurements over time.
- `road_id` is the main join key across the HERE files.

### TomTom Data Model

TomTom data forms a location/network-centric model:

- `houston_intersections_master` contains the base intersection or location entity.
- `houston_traffic_master` or `houston_traffic_timeseries` adds time-varying traffic snapshots by location.
- `houston_heatmap_data` adds aggregated summary metrics by location.
- `houston_network_edges` defines graph connectivity between locations.
- `id` in the intersections table maps to `location_id` in traffic and heatmap tables.
- `source_id` and `target_id` in the edge table map to intersection IDs.

### Preprocessed Graph Representation

The preprocessing output converts the collected datasets into graph artifacts:

- TomTom intersections become graph nodes.
- TomTom network edges become graph edges.
- HERE road traffic is spatially matched to TomTom nodes and appended as enrichment features.
- The resulting graph artifacts are written by preprocessing to `2_preprocess/data/`.
- Explore scripts read the preprocessing outputs from `../2_preprocess/data/`.

Important note:

- The original preprocessing label file can represent edge-level labels for graph inspection.
- The revised Explore baseline derives node-level labels from denormalized `here_avg_jam_factor` to align with the final node-classification training task.

---

## File Schemas

## HERE Files

### `road_geometry.csv`

Purpose: Static road reference table for the HERE dataset. Each row describes one road and its geometry.

Likely key: `road_id`

| Column | Meaning |
|---|---|
| `road_id` | Unique road identifier used to join the HERE files. |
| `road_name` | Human-readable road name. |
| `functional_class` | Road category or hierarchy level. |
| `road_length_m` | Total road length in meters. |
| `num_points` | Number of coordinate points used in the geometry, when available. |
| `geometry_wkt` | Full road shape stored as WKT `LINESTRING`, when available. |

### `road_speed_limits.csv`

Purpose: Static speed-limit table for the HERE dataset. Each row adds regulatory speed information for a road.

Likely key: `road_id`

| Column | Meaning |
|---|---|
| `road_id` | Unique road identifier matching `road_geometry`. |
| `road_name` | Human-readable road name. |
| `functional_class` | Road category or hierarchy level. |
| `speed_limit_mph` | Posted or modeled speed limit in miles per hour. |

### `timeseries_road_traffic.csv`

Purpose: Dynamic traffic table for the HERE dataset. Each row is one road segment observed at one timestamp.

Likely key: `timestamp + road_id + segment_id`

| Column | Meaning |
|---|---|
| `timestamp` | Datetime when the traffic record was captured. |
| `road_id` | Road identifier linking back to the HERE road tables. |
| `segment_id` | Segment identifier within a road. |
| `segment_length` | Length of the segment in meters. |
| `road_length` | Total road length in meters. |
| `speed` | Observed traffic speed for the segment. |
| `free_flow` | Expected speed under uncongested conditions. |
| `jam_factor` | Congestion severity score. |
| `confidence` | Confidence score for the traffic measurement. |
| `traversability` | Segment status, such as open or closed. |
| `congestion_ratio` | Ratio comparing current speed to free-flow speed. |
| `travel_time` | Estimated time to traverse the segment. |

---

## TomTom Files

### `houston_intersections_master.csv`

Purpose: Master location table for the TomTom dataset. Each row represents one intersection or traffic-related location, plus surrounding context.

Likely key: `id`

| Column | Meaning |
|---|---|
| `id` | Unique location identifier used across TomTom files. |
| `name` | Human-readable location or intersection name. |
| `type` | Location category such as interchange, airport, hospital, park, university, or avenue intersection. |
| `lat` | Latitude of the location. |
| `lon` | Longitude of the location. |
| `roads` | Roads associated with that location, when available. |
| `zip_code` | ZIP code for the location, when available. |
| `zip_prefix` | First digits of the ZIP code used for grouping, when available. |
| `zip_area_type` | Area classification associated with the ZIP region, when available. |
| `population_density` | Population density around the location, when available. |
| `median_income` | Median income for the surrounding area, when available. |
| `business_density` | Density of businesses near the location, when available. |
| `residential_percentage` | Estimated share of nearby land use that is residential, when available. |
| `commercial_percentage` | Estimated share of nearby land use that is commercial, when available. |
| `walkability_score` | Walkability score for the surrounding area, when available. |
| `transit_access_score` | Transit access score for the surrounding area, when available. |
| `capacity` | Capacity-related metric for the location, when applicable. |
| `size_sqft` | Facility size in square feet, when applicable. |
| `beds` | Number of beds for hospital-like facilities, when applicable. |
| `enrollment` | Enrollment value for school-like facilities, when applicable. |
| `students` | Student count for education-related facilities, when applicable. |
| `acres` | Facility or land area in acres, when applicable. |
| `daily_riders` | Daily rider count for transit-related facilities, when applicable. |
| `passengers` | Passenger count for transportation-related facilities, when applicable. |

### `houston_network_edges.csv`

Purpose: Graph edge table for the TomTom dataset. Each row connects one location to another.

Likely key: `source_id + target_id`

| Column | Meaning |
|---|---|
| `source_id` | Origin location identifier. |
| `source_name` | Human-readable name of the origin location. |
| `source_type` | Category of the origin location. |
| `target_id` | Destination location identifier. |
| `target_name` | Human-readable name of the destination location. |
| `target_type` | Category of the destination location. |
| `distance_miles` | Distance between the two connected locations in miles. |
| `connection_type` | Encoded description of the edge type. |

### `houston_traffic_master.csv` or `houston_traffic_timeseries.csv`

Purpose: Dynamic traffic table for the TomTom dataset. Each row records one location at one traffic snapshot.

Likely key: `location_id + timestamp`

| Column | Meaning |
|---|---|
| `location_id` | Location identifier linking back to the master location table. |
| `location_name` | Human-readable location name, when available. |
| `location_type` | Category of the location, when available. |
| `timestamp` | Datetime when the observation was captured. |
| `timestamp_iso` | ISO timestamp, when available. |
| `collection_timestamp` | Timestamp for the collection batch, when available. |
| `unix_timestamp` | Unix timestamp, when available. |
| `date` | Date of the observation, when available. |
| `hour` | Hour of day for the observation. |
| `day_of_week` | Day of week, when available. |
| `isWeekend` | Weekend flag, when available. |
| `snapshot_id` | Snapshot batch identifier, when available. |
| `snapshot_time` | Time-only representation of the snapshot, when available. |
| `speed_mph` | Observed speed in miles per hour. |
| `free_flow_mph` | Expected uncongested speed in miles per hour. |
| `congestion_percent` | Congestion percentage relative to free-flow conditions. |
| `confidence` | Confidence score for the measurement. |
| `road_name` | Road name returned by TomTom, when available. |
| `road_closure` | Road closure flag, when available. |
| `speed_limit_mph` | Speed limit in miles per hour, when available. |
| `latitude` | Latitude of the location at capture time. |
| `longitude` | Longitude of the location at capture time. |

### `houston_heatmap_data.csv`

Purpose: Aggregated location summary table for the TomTom dataset. Each row summarizes congestion and speed statistics for one location.

Likely key: `location_id`

| Column | Meaning |
|---|---|
| `location_id` | Location identifier linking back to the master location table. |
| `location_name` | Human-readable location name, when available. |
| `latitude` | Latitude of the summarized location. |
| `longitude` | Longitude of the summarized location. |
| `avg_congestion` | Average congestion value across observations. |
| `max_congestion` | Maximum congestion value across observations. |
| `congestion_std` | Standard deviation of congestion values. |
| `avg_speed` | Average observed speed across observations. |
| `avg_confidence` | Average confidence score. |

If an external heatmap file is missing, the updated exploration utility can synthesize a heatmap-style summary from the traffic table by grouping by `location_id`.

---

## Preprocessed Graph Artifacts

The preprocessing team writes graph-ready arrays to `2_preprocess/data/`.

### Main Artifacts

| File | Meaning |
|---|---|
| `vertex_features.npy` | Normalized node feature matrix. Each row is one graph node / intersection. |
| `vertex_feature_names.csv` | Feature names for columns in `vertex_features.npy`. |
| `vertex_feature_mins.npy` | Feature-wise minimum values used for min-max normalization. |
| `vertex_feature_maxs.npy` | Feature-wise maximum values used for min-max normalization. |
| `vertex_metadata.csv` | Node metadata such as ID, name, type, latitude, and longitude. |
| `edge_index.npy` | Graph edge index, usually shape `(2, E)` or `(E, 2)`. |
| `edge_features.npy` | Edge feature matrix. |
| `edge_feature_names.csv` | Feature names for columns in `edge_features.npy`. |
| `labels.npy` | Original preprocessing label array. This can be edge-level depending on the preprocessing output. |

### Preprocessed Graph Notes

- TomTom intersections become graph vertices.
- TomTom network edges define graph connectivity.
- HERE road segments are spatially matched to TomTom intersections.
- HERE enrichment features include nearby road count, average speed, average free-flow speed, average jam factor, congestion ratio, and speed-limit summaries.
- Node features combine TomTom context, POI/location-type indicators, demographic/contextual variables, and HERE enrichment.
- Edge features include distance and encoded connection type.
- The revised Explore baseline derives node-level labels from denormalized `here_avg_jam_factor` rather than directly using original edge-level preprocessing labels.

---

## Relationship Summary

- `road_geometry.road_id` is the canonical road identifier for the HERE datasets.
- `road_speed_limits.road_id` is a static extension of `road_geometry`.
- `timeseries_road_traffic.road_id` links traffic observations back to HERE road geometry.
- A practical HERE traffic row identifier is `(timestamp, road_id, segment_id)`.
- `houston_intersections_master.id` is the canonical location identifier for the TomTom datasets.
- `houston_traffic_master.location_id` or `houston_traffic_timeseries.location_id` links traffic snapshots back to TomTom intersections.
- `houston_heatmap_data.location_id` links aggregate summaries back to TomTom intersections.
- `houston_network_edges.source_id` and `houston_network_edges.target_id` link graph edges back to TomTom intersections.
- HERE road traffic is spatially matched to TomTom intersections during preprocessing, not joined through a direct natural key.

---

## Mermaid ERD

```mermaid
erDiagram
    ROAD_GEOMETRY {
        string road_id PK
        string road_name
        int functional_class
        float road_length_m
        int num_points
        string geometry_wkt
    }

    ROAD_SPEED_LIMITS {
        string road_id PK, FK
        string road_name
        int functional_class
        float speed_limit_mph
    }

    TIMESERIES_ROAD_TRAFFIC {
        datetime timestamp PK
        string road_id FK
        string segment_id PK
        float segment_length
        float road_length
        float speed
        float free_flow
        float jam_factor
        float confidence
        string traversability
        float congestion_ratio
        float travel_time
    }

    HOUSTON_INTERSECTIONS_MASTER {
        string id PK
        string name
        string type
        float lat
        float lon
        string roads
        int zip_code
        string zip_area_type
        float population_density
        float median_income
        float business_density
        float walkability_score
        float transit_access_score
    }

    HOUSTON_TRAFFIC_MASTER {
        string location_id FK
        string location_name
        string location_type
        datetime timestamp PK
        string timestamp_iso
        datetime collection_timestamp
        int unix_timestamp
        string date
        int hour
        string day_of_week
        boolean isWeekend
        float speed_mph
        float free_flow_mph
        float congestion_percent
        float confidence
        string road_name
        boolean road_closure
        float latitude
        float longitude
    }

    HOUSTON_HEATMAP_DATA {
        string location_id PK, FK
        string location_name
        float latitude
        float longitude
        float avg_congestion
        float max_congestion
        float congestion_std
        float avg_speed
        float avg_confidence
    }

    HOUSTON_NETWORK_EDGES {
        string source_id FK
        string source_name
        string source_type
        string target_id FK
        string target_name
        string target_type
        float distance_miles
        string connection_type
    }

    PREPROCESSED_GRAPH {
        string vertex_features
        string edge_index
        string edge_features
        string vertex_metadata
        string labels
    }

    ROAD_GEOMETRY ||--|| ROAD_SPEED_LIMITS : "road_id"
    ROAD_GEOMETRY ||--o{ TIMESERIES_ROAD_TRAFFIC : "road_id"

    HOUSTON_INTERSECTIONS_MASTER ||--o{ HOUSTON_TRAFFIC_MASTER : "id -> location_id"
    HOUSTON_INTERSECTIONS_MASTER ||--o{ HOUSTON_HEATMAP_DATA : "id -> location_id"
    HOUSTON_INTERSECTIONS_MASTER ||--o{ HOUSTON_NETWORK_EDGES : "id -> source_id"
    HOUSTON_INTERSECTIONS_MASTER ||--o{ HOUSTON_NETWORK_EDGES : "id -> target_id"

    ROAD_GEOMETRY }o..o{ HOUSTON_INTERSECTIONS_MASTER : "spatial enrichment"
    HOUSTON_INTERSECTIONS_MASTER ||--|| PREPROCESSED_GRAPH : "nodes"
    HOUSTON_NETWORK_EDGES ||--|| PREPROCESSED_GRAPH : "edges"