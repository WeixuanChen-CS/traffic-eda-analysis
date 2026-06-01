import os

import pandas as pd

from utils import (
    build_cv_summary,
    build_day_coverage_summary,
    build_hour_coverage_summary,
    build_missing_summary,
    build_outlier_summary,
    build_std_summary,
    build_time_granularity_summary,
    ensure_output_dirs,
    format_timedelta,
    get_dataset_paths,
    load_tomtom_data,
    plot_categorical_distribution,
    plot_correlation_matrix,
    plot_hourly_traffic_trends,
    plot_hourly_observations,
    plot_missingness_heatmap,
    plot_numeric_distribution,
    plot_time_bucket_counts,
)

PATHS = get_dataset_paths("tomtom", "Everest Nguyen - Tom Tom")
DATA_DIR = PATHS["data_dir"]
OUTPUT_DIR = PATHS["output_dir"]
TARGETS_DIR = PATHS["targets_dir"]
MPLCONFIG_DIR = PATHS["mplconfig_dir"]

os.environ.setdefault("MPLCONFIGDIR", str(MPLCONFIG_DIR))

INPUT_FEATURES = [
    "location_type",
    "zip_area_type",
    "population_density",
    "median_income",
    "business_density",
    "residential_percentage",
    "commercial_percentage",
    "walkability_score",
    "transit_access_score",
    "avg_congestion",
    "max_congestion",
    "congestion_std",
    "avg_speed",
    "avg_confidence",
]

TARGET_SPECS = {
    "speed_mph": "continuous",
    "congestion_percent": "continuous",
    "free_flow_mph": "continuous",
}

"""
Main summary of TomTom data, without target-specific analysis.
"""


def build_overview(
    intersections: pd.DataFrame,
    edges: pd.DataFrame,
    traffic: pd.DataFrame,
    heatmap: pd.DataFrame,
    merged: pd.DataFrame,
) -> dict[str, int]:
    has_intersection_match = merged["location_id"].isin(intersections["id"])
    has_heatmap_match = merged["location_id"].isin(heatmap["location_id"])
    duplicate_subset = [
        column
        for column in ["location_id", "timestamp", "snapshot_id"]
        if column in traffic.columns
    ]
    return {
        "intersection_rows": len(intersections),
        "edge_rows": len(edges),
        "traffic_rows": len(traffic),
        "heatmap_rows": len(heatmap),
        "duplicate_traffic_rows": int(traffic.duplicated(subset=duplicate_subset).sum()),
        "missing_intersection_joins": int((~has_intersection_match).sum()),
        "missing_heatmap_joins": int((~has_heatmap_match).sum()),
    }


def build_invalid_summary(merged: pd.DataFrame) -> pd.DataFrame:
    checks = {
        "negative_speed_mph": int((merged["speed_mph"] < 0).sum()),
        "negative_free_flow_mph": int((merged["free_flow_mph"] < 0).sum()),
        "congestion_percent_out_of_range": int(
            (
                (merged["congestion_percent"] < 0)
                | (merged["congestion_percent"] > 100)
            ).sum()
        ),
        "confidence_out_of_range": int(
            ((merged["confidence"] < 0) | (merged["confidence"] > 1)).sum()
        ),
        "latitude_out_of_range": int(
            ((merged["latitude"] < -90) | (merged["latitude"] > 90)).sum()
        ),
        "longitude_out_of_range": int(
            ((merged["longitude"] < -180) | (merged["longitude"] > 180)).sum()
        ),
    }
    return pd.DataFrame({"check": list(checks.keys()), "count": list(checks.values())})


def make_feature_distribution_plots(
    merged: pd.DataFrame,
    hour_coverage_summary: pd.DataFrame,
    bucket_summary: pd.DataFrame,
) -> None:
    plot_missingness_heatmap(
        merged,
        "TomTom Missingness Heatmap",
        OUTPUT_DIR / "missingness_heatmap.png",
    )
    plot_correlation_matrix(
        merged,
        "TomTom Correlation Matrix",
        OUTPUT_DIR / "correlation_matrix.png",
    )

    feature_plots = [
        (
            "location_type",
            "Location Type Distribution",
            "Location Type",
            "location_type_distribution.png",
            "categorical",
        ),
        (
            "zip_area_type",
            "ZIP Area Type Distribution",
            "ZIP Area Type",
            "zip_area_type_distribution.png",
            "categorical",
        ),
    ]

    for column, title, xlabel, filename, plot_kind in feature_plots:
        if column not in merged.columns:
            continue
        if plot_kind == "categorical":
            plot_categorical_distribution(
                merged, column, title, xlabel, OUTPUT_DIR / filename, rotation=30
            )
        else:
            plot_numeric_distribution(
                merged, column, title, xlabel, OUTPUT_DIR / filename
            )

    plot_hourly_observations(
        hour_coverage_summary,
        "TomTom Observations by Hour of Day",
        OUTPUT_DIR / "hourly_observations_distribution.png",
    )
    plot_hourly_traffic_trends(
        merged,
        [
            ("speed_mph", "Speed (mph)"),
            ("congestion_percent", "Congestion Percent"),
            ("free_flow_mph", "Free Flow Speed (mph)"),
        ],
        "TomTom Hourly Traffic Trends",
        OUTPUT_DIR / "hourly_traffic_trends.png",
    )
    plot_time_bucket_counts(
        bucket_summary,
        "TomTom Raw Time Coverage by Aggregation Bin",
        OUTPUT_DIR / "raw_time_bucket_coverage.png",
    )


def write_main_summary(
    overview: dict[str, int],
    missing_summary: pd.DataFrame,
    invalid_summary: pd.DataFrame,
    std_summary: pd.DataFrame,
    cv_summary: pd.DataFrame,
    outlier_summary: pd.DataFrame,
    day_coverage_summary: pd.DataFrame,
    time_summary: dict[str, object],
    bucket_summary: pd.DataFrame,
) -> None:
    available_input_features = [feature for feature in INPUT_FEATURES if feature in missing_summary["column"].values]
    lines = [
        "# TomTom Dataset Main Summary",
        "",
        "## Inputs And Predicted Variables",
        "",
        "- Recommended input features:",
    ]

    for feature in available_input_features:
        lines.append(f"- `{feature}`")

    lines.extend(["", "- Candidate predicted variables:"])
    for target, target_type in TARGET_SPECS.items():
        lines.append(f"- `{target}`: {target_type}")

    lines.extend(
        [
            "",
            "## Raw Time Granularity",
            "",
            f"- Raw timestamp range: {time_summary['min_timestamp']} to {time_summary['max_timestamp']}",
            f"- Overall span: {format_timedelta(time_summary['overall_span'])}",
            f"- Unique timestamps: {time_summary['unique_timestamps']}",
            f"- Unique locations: {time_summary['entities']}",
            f"- Median global snapshot spacing: {format_timedelta(time_summary['median_global_delta'])}",
            f"- Median within-location spacing: {format_timedelta(time_summary['median_entity_delta'])}",
            f"- Median timestamps per location: {time_summary['median_timestamps_per_entity']}",
            f"- Max timestamps per location: {time_summary['max_timestamps_per_entity']}",
            "",
            "### Non-empty Time Bins",
            "",
        ]
    )

    for row in bucket_summary.itertuples(index=False):
        lines.append(
            f"- `{row.bucket}`: bins={row.non_empty_bins}, avg_observations={row.avg_observations}, max_observations={row.max_observations}"
        )

    lines.extend([
        "",
        "## Overview",
        "",
        f"- Intersection rows: {overview['intersection_rows']}",
        f"- Edge rows: {overview['edge_rows']}",
        f"- Traffic rows: {overview['traffic_rows']}",
        f"- Heatmap rows: {overview['heatmap_rows']}",
        f"- Duplicate traffic rows: {overview['duplicate_traffic_rows']}",
        f"- Missing intersection joins: {overview['missing_intersection_joins']}",
        f"- Missing heatmap joins: {overview['missing_heatmap_joins']}",
        "",
        "## Highest Missingness",
        "",
    ])

    for row in missing_summary.head(10).itertuples(index=False):
        lines.append(f"- `{row.column}`: {row.null_count} nulls ({row.null_pct}%)")

    lines.extend(["", "## Invalid Or Impossible Values", ""])
    for row in invalid_summary.itertuples(index=False):
        lines.append(f"- `{row.check}`: {row.count}")

    lines.extend(["", "## Highest Standard Deviation Features", ""])
    for row in std_summary.head(8).itertuples(index=False):
        lines.append(f"- `{row.column}`: std_dev={row.std_dev:.3f}")

    lines.extend(["", "## Highest Coefficient Of Variation Features", ""])
    for row in cv_summary.head(8).itertuples(index=False):
        lines.append(f"- `{row.column}`: cv={row.cv:.3f}")

    lines.extend(["", "## Highest Outlier Counts", ""])
    total_outliers = int(outlier_summary["outlier_count"].sum())
    lines.append(f"- Total outlier values across numeric columns: {total_outliers}")
    for row in outlier_summary.head(8).itertuples(index=False):
        lines.append(
            f"- `{row.column}`: {row.outlier_count} outliers ({row.outlier_pct}%)"
        )

    lines.extend(["", "## Day Coverage", ""])
    for row in day_coverage_summary.itertuples(index=False):
        lines.append(f"- `{row.day_name}`: observations={row.observations}")

    (OUTPUT_DIR / "main_summary.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main() -> None:
    ensure_output_dirs(OUTPUT_DIR, TARGETS_DIR, MPLCONFIG_DIR)
    intersections, edges, traffic, heatmap, merged = load_tomtom_data(DATA_DIR)

    overview = build_overview(intersections, edges, traffic, heatmap, merged)
    missing_summary = build_missing_summary(merged)
    invalid_summary = build_invalid_summary(merged)
    std_summary = build_std_summary(merged)
    cv_summary = build_cv_summary(merged)
    outlier_summary = build_outlier_summary(merged)
    day_coverage_summary = build_day_coverage_summary(merged, "location_id")
    hour_coverage_summary = build_hour_coverage_summary(merged, "location_id")
    time_summary, bucket_summary = build_time_granularity_summary(
        traffic, "timestamp", "location_id"
    )

    make_feature_distribution_plots(merged, hour_coverage_summary, bucket_summary)
    write_main_summary(
        overview,
        missing_summary,
        invalid_summary,
        std_summary,
        cv_summary,
        outlier_summary,
        day_coverage_summary,
        time_summary,
        bucket_summary,
    )
    print(f"Wrote TomTom main summary to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
