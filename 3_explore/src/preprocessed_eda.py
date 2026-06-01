import os

import pandas as pd

from utils import (
    build_graph_network_summary,
    build_std_summary,
    ensure_output_dirs,
    get_preprocessed_paths,
    load_preprocessed_graph,
    plot_component_size_distribution,
    plot_correlation_matrix,
    plot_degree_distribution,
    plot_feature_boxplots_by_label,
    plot_label_distribution,
    plot_numeric_distribution,
    plot_spatial_metric,
    plot_top_hubs,
)

PATHS = get_preprocessed_paths("preprocessed")
GRAPH_DIR = PATHS["graph_dir"]
OUTPUT_DIR = PATHS["output_dir"]
MPLCONFIG_DIR = PATHS["mplconfig_dir"]

os.environ.setdefault("MPLCONFIGDIR", str(MPLCONFIG_DIR))

LABEL_NAMES = ["free_flow", "moderate", "heavy", "severe"]
INPUT_FEATURE_GROUPS = [
    "TomTom spatial and demographic node features",
    "TomTom POI and location-type indicators",
    "HERE enrichment features such as nearby road count, avg speed, and avg jam factor",
]
PREDICTED_VARIABLE = "congestion_label"
PREDICTED_TYPE = "discrete"


def build_overview(
    node_features: pd.DataFrame,
    labels: pd.DataFrame,
    edge_index: pd.DataFrame,
) -> dict[str, float]:
    degree_counts = pd.concat([edge_index["source"], edge_index["target"]]).value_counts()
    disconnected_nodes = int(len(node_features) - degree_counts.index.nunique())
    here_coverage = int((node_features["here_nearby_road_count"] > 0).sum())
    return {
        "node_rows": len(node_features),
        "node_feature_count": node_features.shape[1],
        "edge_rows": len(edge_index),
        "label_count": labels["label"].nunique(),
        "disconnected_nodes": disconnected_nodes,
        "avg_degree": round((2 * len(edge_index)) / len(node_features), 2),
        "nodes_with_here_coverage": here_coverage,
        "here_coverage_pct": round((here_coverage / len(node_features)) * 100, 2),
    }


def make_preprocessed_plots(
    node_features: pd.DataFrame,
    metadata: pd.DataFrame,
    labels: pd.DataFrame,
    edge_index: pd.DataFrame,
    component_summary: pd.DataFrame,
    hub_summary: pd.DataFrame,
) -> None:
    labeled = node_features.copy()
    labeled["congestion_label"] = labels["label"].map(dict(enumerate(LABEL_NAMES)))

    plot_correlation_matrix(
        node_features,
        "Preprocessed Correlation Matrix",
        OUTPUT_DIR / "correlation_matrix.png",
    )
    plot_numeric_distribution(
        node_features,
        "here_nearby_road_count",
        "HERE Enrichment Coverage",
        "Normalized Nearby HERE Road Count",
        OUTPUT_DIR / "here_enrichment_coverage.png",
        bins=20,
        kde=False,
    )
    plot_label_distribution(
        labels["label"],
        "Preprocessed Label Distribution",
        OUTPUT_DIR / "label_distribution.png",
        label_names=LABEL_NAMES,
    )
    plot_degree_distribution(
        edge_index,
        len(node_features),
        "Preprocessed Node Degree Distribution",
        OUTPUT_DIR / "degree_distribution.png",
    )
    plot_component_size_distribution(
        component_summary,
        "Preprocessed Connected Component Sizes",
        OUTPUT_DIR / "component_size_distribution.png",
    )
    plot_top_hubs(
        hub_summary,
        "Preprocessed Top Hub Nodes",
        OUTPUT_DIR / "top_hubs.png",
    )
    plot_feature_boxplots_by_label(
        labeled,
        "congestion_label",
        [
            ("here_avg_speed_mph", "HERE Avg Speed (mph)"),
            ("here_avg_jam_factor", "HERE Avg Jam Factor"),
            ("walkability_score", "Walkability Score"),
            ("business_density", "Business Density"),
        ],
        "Preprocessed Feature Box Plots by Label",
        OUTPUT_DIR / "feature_boxplots_by_label.png",
    )
    plot_spatial_metric(
        metadata,
        node_features["here_avg_jam_factor"],
        "Spatial HERE Jam Factor",
        "Normalized HERE Avg Jam Factor",
        OUTPUT_DIR / "spatial_here_enrichment.png",
    )


def write_main_summary(
    overview: dict[str, float],
    std_summary: pd.DataFrame,
    labels: pd.DataFrame,
    network_overview: dict[str, float],
    component_summary: pd.DataFrame,
    neighborhood_summary: pd.DataFrame,
) -> None:
    label_counts = labels["label"].value_counts().sort_index()
    lines = [
        "# Preprocessed Graph Main Summary",
        "",
        "## Inputs And Predicted Variable",
        "",
        "- Input feature groups:",
    ]

    for feature_group in INPUT_FEATURE_GROUPS:
        lines.append(f"- {feature_group}")

    lines.extend(
        [
            "",
            f"- Predicted variable: `{PREDICTED_VARIABLE}`",
            f"- Variable type: {PREDICTED_TYPE}",
            "",
            "## Overview",
            "",
        ]
    )

    lines.extend([
        f"- Node rows: {overview['node_rows']}",
        f"- Node feature count: {overview['node_feature_count']}",
        f"- Edge rows: {overview['edge_rows']}",
        f"- Label classes present: {overview['label_count']}",
        f"- Average degree: {overview['avg_degree']}",
        f"- Disconnected nodes: {overview['disconnected_nodes']}",
        f"- Nodes with HERE coverage: {overview['nodes_with_here_coverage']} ({overview['here_coverage_pct']}%)",
        "",
        "## Network Analytics",
        "",
        f"- Connected components: {network_overview['component_count']}",
        f"- Largest component size: {network_overview['largest_component_size']} ({network_overview['largest_component_pct']}%)",
        f"- Isolated nodes: {network_overview['isolated_nodes']}",
        f"- Median node degree: {network_overview['hub_degree_median']}",
        f"- Max node degree: {network_overview['hub_degree_max']}",
        "",
        "### Largest Components",
        "",
    ])

    for row in component_summary.head(5).itertuples(index=False):
        lines.append(
            f"- `component_{row.component_id}`: size={row.size}, edge_volume={row.edge_volume}"
        )

    lines.extend(["", "### Hub Neighborhoods", ""])
    for row in neighborhood_summary.itertuples(index=False):
        lines.append(
            f"- `{row.name}` ({row.type}): degree={row.degree}, neighbor_avg_degree={row.neighbor_avg_degree}, dominant_neighbor_label={row.dominant_neighbor_label}"
        )

    lines.extend([
        "",
        "## Label Distribution",
        "",
    ])

    for label_index, label_name in enumerate(LABEL_NAMES):
        lines.append(f"- `{label_name}`: {int(label_counts.get(label_index, 0))}")

    lines.extend(["", "## Highest Standard Deviation Features", ""])
    for row in std_summary.head(10).itertuples(index=False):
        lines.append(f"- `{row.column}`: std_dev={row.std_dev:.3f}")

    (OUTPUT_DIR / "main_summary.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )


def main() -> None:
    ensure_output_dirs(OUTPUT_DIR, OUTPUT_DIR, MPLCONFIG_DIR)
    targets_dir = OUTPUT_DIR / "targets"
    if targets_dir.exists() and not any(targets_dir.iterdir()):
        targets_dir.rmdir()

    node_features, metadata, labels, edge_index, _ = load_preprocessed_graph(GRAPH_DIR)

    overview = build_overview(node_features, labels, edge_index)
    std_summary = build_std_summary(node_features)
    network_overview, component_summary, hub_summary, neighborhood_summary = (
        build_graph_network_summary(metadata, labels, edge_index)
    )

    make_preprocessed_plots(
        node_features,
        metadata,
        labels,
        edge_index,
        component_summary,
        hub_summary,
    )
    write_main_summary(
        overview,
        std_summary,
        labels,
        network_overview,
        component_summary,
        neighborhood_summary,
    )
    print(f"Wrote preprocessed main summary to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
