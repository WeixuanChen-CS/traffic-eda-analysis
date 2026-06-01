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
    load_here_data,
    plot_categorical_distribution,
    plot_correlation_matrix,
    plot_hourly_traffic_trends,
    plot_hourly_observations,
    plot_missingness_heatmap,
    plot_numeric_distribution,
    plot_time_bucket_counts,
)

PATHS = get_dataset_paths("here", "Aakash Agarwal - HERE")
DATA_DIR = PATHS["data_dir"]
OUTPUT_DIR = PATHS["output_dir"]
TARGETS_DIR = PATHS["targets_dir"]
MPLCONFIG_DIR = PATHS["mplconfig_dir"]

os.environ.setdefault("MPLCONFIGDIR", str(MPLCONFIG_DIR))

INPUT_FEATURES = [
    "segment_length",
    "road_length",
    "free_flow",
    "confidence",
    "functional_class",
    "road_length_m",
    "speed_limit_mph",
]

TARGET_SPECS = {
    "speed": "continuous",
    "jam_factor": "continuous",
    "congestion_ratio": "continuous",
    "travel_time": "continuous",
}

"""
Main summary of HERE data, without target-specific analysis.

This file can be done with c++, since we are just calling python functions
"""


def build_overview(
    traffic: pd.DataFrame,
    geometry: pd.DataFrame,
    speed_limits: pd.DataFrame,
    merged: pd.DataFrame,
) -> dict[str, int]:
    has_speed_limit_match = merged["road_id"].isin(speed_limits["road_id"])
    matched_speed_with_missing_value = int(
        (has_speed_limit_match & merged["speed_limit_mph"].isna()).sum()
    )
    return {
        "traffic_rows": len(traffic),
        "geometry_rows": len(geometry),
        "speed_limit_rows": len(speed_limits),
        "duplicate_traffic_rows": int(traffic.duplicated().sum()),
        "missing_geometry_joins": int(merged["road_length_m"].isna().sum()),
        "missing_speed_limit_joins": int((~has_speed_limit_match).sum()),
        "missing_speed_limit_values": matched_speed_with_missing_value,
    }


def build_invalid_summary(merged: pd.DataFrame) -> pd.DataFrame:
    checks = {
        "negative_speed": (merged["speed"] < 0).sum(),
        "negative_free_flow": (merged["free_flow"] < 0).sum(),
        "negative_travel_time": (merged["travel_time"] < 0).sum(),
        "non_positive_segment_length": (merged["segment_length"] <= 0).sum(),
        "jam_factor_out_of_range": (
            (merged["jam_factor"] < 0) | (merged["jam_factor"] > 10)
        ).sum(),
        "confidence_out_of_range": (
            (merged["confidence"] < 0) | (merged["confidence"] > 1)
        ).sum(),
    }
    return pd.DataFrame({"check": list(checks.keys()), "count": list(checks.values())})


def make_feature_distribution_plots(
    merged: pd.DataFrame,
    hour_coverage_summary: pd.DataFrame,
    bucket_summary: pd.DataFrame,
) -> None:
    plot_missingness_heatmap(
        merged,
        "HERE Missingness Heatmap",
        OUTPUT_DIR / "missingness_heatmap.png",
    )
    plot_correlation_matrix(
        merged,
        "HERE Correlation Matrix",
        OUTPUT_DIR / "correlation_matrix.png",
    )

    feature_plots = [
        (
            "speed_limit_mph",
            "Speed Limit Distribution",
            "Speed Limit (mph)",
            "speed_limit_distribution.png",
            "numeric",
        ),
        (
            "functional_class",
            "Functional Class Distribution",
            "Functional Class",
            "functional_class_distribution.png",
            "categorical",
        ),
    ]

    for column, title, xlabel, filename, plot_kind in feature_plots:
        if plot_kind == "categorical":
            plot_categorical_distribution(
                merged, column, title, xlabel, OUTPUT_DIR / filename
            )
        else:
            plot_numeric_distribution(
                merged, column, title, xlabel, OUTPUT_DIR / filename
            )

    plot_hourly_observations(
        hour_coverage_summary,
        "HERE Observations by Hour of Day",
        OUTPUT_DIR / "hourly_observations_distribution.png",
    )
    plot_hourly_traffic_trends(
        merged,
        [
            ("speed", "Speed"),
            ("jam_factor", "Jam Factor"),
            ("travel_time", "Travel Time"),
        ],
        "HERE Hourly Traffic Trends",
        OUTPUT_DIR / "hourly_traffic_trends.png",
    )
    plot_time_bucket_counts(
        bucket_summary,
        "HERE Raw Time Coverage by Aggregation Bin",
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
    lines = [
        "# HERE Dataset Main Summary",
        "",
        "## Inputs And Predicted Variables",
        "",
        "- Recommended input features:",
    ]

    for feature in INPUT_FEATURES:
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
            f"- Unique roads: {time_summary['entities']}",
            f"- Median global snapshot spacing: {format_timedelta(time_summary['median_global_delta'])}",
            f"- Median timestamps per road: {time_summary['median_timestamps_per_entity']}",
            f"- Max timestamps per road: {time_summary['max_timestamps_per_entity']}",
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
        f"- Traffic rows: {overview['traffic_rows']}",
        f"- Geometry rows: {overview['geometry_rows']}",
        f"- Speed-limit rows: {overview['speed_limit_rows']}",
        f"- Duplicate traffic rows: {overview['duplicate_traffic_rows']}",
        f"- Missing geometry joins: {overview['missing_geometry_joins']}",
        f"- Missing speed-limit joins: {overview['missing_speed_limit_joins']}",
        f"- Missing speed-limit values after successful join: {overview['missing_speed_limit_values']}",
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
    traffic, geometry, speed_limits, merged = load_here_data(DATA_DIR)

    overview = build_overview(traffic, geometry, speed_limits, merged)
    missing_summary = build_missing_summary(merged)
    invalid_summary = build_invalid_summary(merged)
    std_summary = build_std_summary(merged)
    cv_summary = build_cv_summary(merged)
    outlier_summary = build_outlier_summary(merged)
    day_coverage_summary = build_day_coverage_summary(merged, "road_id")
    hour_coverage_summary = build_hour_coverage_summary(merged, "road_id")
    time_summary, bucket_summary = build_time_granularity_summary(
        traffic, "timestamp", "road_id"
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
    print(f"Wrote HERE main summary to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
