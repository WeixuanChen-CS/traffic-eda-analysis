import os

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from utils import (
    build_target_correlation_summary,
    ensure_output_dirs,
    get_dataset_paths,
    load_tomtom_data,
    plot_target_boxplots,
    save_plot,
)

PATHS = get_dataset_paths("tomtom", "Everest Nguyen - Tom Tom")
DATA_DIR = PATHS["data_dir"]
OUTPUT_DIR = PATHS["output_dir"]
TARGETS_DIR = PATHS["targets_dir"]
MPLCONFIG_DIR = PATHS["mplconfig_dir"]

os.environ.setdefault("MPLCONFIGDIR", str(MPLCONFIG_DIR))

TARGET_SPECS = {
    "speed_mph": {"label": "Speed (mph)", "type": "continuous"},
    "congestion_percent": {"label": "Congestion Percent", "type": "continuous"},
    "free_flow_mph": {"label": "Free Flow Speed (mph)", "type": "continuous"},
}

CORRELATION_COLUMNS = [
    "speed_mph",
    "free_flow_mph",
    "congestion_percent",
    "confidence",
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

LEAKAGE_RISKS = {
    "speed_mph": ["avg_speed", "free_flow_mph"],
    "congestion_percent": ["avg_congestion", "max_congestion"],
    "free_flow_mph": ["avg_speed", "speed_mph"],
}

"""
Computed summary on target-specific TomTom data.
"""


def build_target_outlier_summary(
    merged: pd.DataFrame, target_column: str
) -> tuple[int, float]:
    series = merged[target_column].dropna()
    if series.empty:
        return 0, 0.0
    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1
    lower_bound = q1 - (1.5 * iqr)
    upper_bound = q3 + (1.5 * iqr)
    outlier_count = int(((series < lower_bound) | (series > upper_bound)).sum())
    outlier_pct = round((outlier_count / len(series)) * 100, 2)
    return outlier_count, outlier_pct


def write_targets_summary(
    merged: pd.DataFrame,
    correlation_summaries: dict[str, tuple[dict[str, str], pd.DataFrame]],
    target_outlier_summaries: dict[str, tuple[int, float]],
) -> None:
    available_inputs = [feature for feature in INPUT_FEATURES if feature in merged.columns]
    lines = [
        "# TomTom Target Summary",
        "",
        "## Modeling Frame",
        "",
        "- Inputs considered:",
    ]

    for feature in available_inputs:
        lines.append(f"- `{feature}`")

    lines.extend(["", "- Candidate targets:"])
    for target_column, target_spec in TARGET_SPECS.items():
        lines.append(f"- `{target_column}`: {target_spec['type']}")

    lines.extend(["", "## Target Details", ""])

    for target_column, target_spec in TARGET_SPECS.items():
        correlation_summary = correlation_summaries[target_column][1]
        outlier_count, outlier_pct = target_outlier_summaries[target_column]
        lines.extend(
            [
                f"## {target_spec['label']}",
                "",
                f"- Target type: {target_spec['type']}",
                f"- Outliers (IQR method): {outlier_count} ({outlier_pct}%)",
                f"- Leakage-risk companion features: {', '.join(f'`{item}`' for item in LEAKAGE_RISKS[target_column])}",
                "- Strongest feature correlations:",
            ]
        )

        for row in correlation_summary.head(8).itertuples(index=False):
            lines.append(
                f"  - `{row.column}`: correlation={row.correlation_to_target:.3f}"
            )

        lines.append("")

    (TARGETS_DIR / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def plot_combined_target_distributions(merged: pd.DataFrame) -> None:
    items = list(TARGET_SPECS.items())
    fig, axes = plt.subplots(len(items), 1, figsize=(11, 4 * len(items)))
    if len(items) == 1:
        axes = [axes]

    for ax, (target_column, target_spec) in zip(axes, items):
        plot_data = merged[merged[target_column].notna()]
        sns.histplot(data=plot_data, x=target_column, bins=30, kde=True, ax=ax)
        ax.set_title(str(target_spec["label"]))
        ax.set_xlabel(str(target_spec["label"]))
        ax.set_ylabel("Count")

    fig.suptitle("TomTom Target Distributions", y=0.995)
    save_plot(fig, TARGETS_DIR / "combined_target_distributions.png")


def plot_combined_target_correlations(
    correlation_summaries: dict[str, tuple[dict[str, str], pd.DataFrame]],
) -> None:
    items = list(correlation_summaries.items())
    fig, axes = plt.subplots(len(items), 1, figsize=(11, 4.5 * len(items)))
    if len(items) == 1:
        axes = [axes]

    for ax, (_, (target_spec, correlation_summary)) in zip(axes, items):
        top_correlations = (
            correlation_summary.head(8).copy().sort_values("correlation_to_target")
        )
        sns.barplot(
            data=top_correlations,
            x="correlation_to_target",
            y="column",
            orient="h",
            ax=ax,
        )
        ax.set_title(str(target_spec["label"]))
        ax.set_xlabel("Correlation")
        ax.set_ylabel("Feature")

    fig.suptitle("TomTom Top Feature Correlations by Target", y=0.995)
    save_plot(fig, TARGETS_DIR / "combined_top_correlations.png")


def plot_target_boxplot_summary(merged: pd.DataFrame) -> None:
    plot_target_boxplots(
        merged,
        TARGET_SPECS,
        "TomTom Target Box Plots",
        TARGETS_DIR / "target_boxplots.png",
    )


def main() -> None:
    ensure_output_dirs(OUTPUT_DIR, TARGETS_DIR, MPLCONFIG_DIR)
    _, _, _, _, merged = load_tomtom_data(DATA_DIR)
    correlation_summaries: dict[str, tuple[dict[str, str], pd.DataFrame]] = {}
    target_outlier_summaries: dict[str, tuple[int, float]] = {}

    legacy_hourly_plot = TARGETS_DIR / "combined_hourly_targets.png"
    if legacy_hourly_plot.exists():
        legacy_hourly_plot.unlink()

    for target_column, target_spec in TARGET_SPECS.items():
        correlation_summary = build_target_correlation_summary(
            merged, target_column, CORRELATION_COLUMNS
        )
        correlation_summaries[target_column] = (target_spec, correlation_summary)
        target_outlier_summaries[target_column] = build_target_outlier_summary(
            merged, target_column
        )

    write_targets_summary(merged, correlation_summaries, target_outlier_summaries)
    plot_combined_target_distributions(merged)
    plot_combined_target_correlations(correlation_summaries)
    plot_target_boxplot_summary(merged)
    print(f"Wrote TomTom target analysis to {TARGETS_DIR}")


if __name__ == "__main__":
    main()
