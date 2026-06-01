from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.figure import Figure

"""
Functions shared between files
"""


def _latest_csv(data_dir: Path, pattern: str) -> Path:
    matches = list(data_dir.glob(pattern))
    if not matches:
        raise FileNotFoundError(f"No files matched {pattern} in {data_dir}")
    return max(matches, key=lambda path: path.stat().st_mtime)


def _first_existing_path(data_dir: Path, candidates: list[str]) -> Path:
    for candidate in candidates:
        path = data_dir / candidate
        if path.exists():
            return path
    raise FileNotFoundError(
        f"No files matched any candidate in {data_dir}: {', '.join(candidates)}"
    )


def _latest_matching_any(data_dir: Path, patterns: list[str]) -> Path:
    matches: list[Path] = []
    for pattern in patterns:
        matches.extend(data_dir.glob(pattern))
    if not matches:
        raise FileNotFoundError(
            f"No files matched any pattern in {data_dir}: {', '.join(patterns)}"
        )
    return max(matches, key=lambda path: path.stat().st_mtime)


def _build_tomtom_heatmap_from_traffic(traffic: pd.DataFrame) -> pd.DataFrame:
    required = {"location_id", "congestion_percent", "speed_mph", "confidence"}
    if not required.issubset(traffic.columns):
        missing = sorted(required.difference(traffic.columns))
        raise KeyError(
            "Cannot synthesize TomTom heatmap without traffic columns: "
            + ", ".join(missing)
        )

    heatmap = (
        traffic.groupby("location_id", dropna=False)
        .agg(
            avg_congestion=("congestion_percent", "mean"),
            max_congestion=("congestion_percent", "max"),
            congestion_std=("congestion_percent", "std"),
            avg_speed=("speed_mph", "mean"),
            avg_confidence=("confidence", "mean"),
        )
        .reset_index()
    )
    heatmap["congestion_std"] = heatmap["congestion_std"].fillna(0.0)
    return heatmap


def get_dataset_paths(dataset_name: str, data_folder: str) -> dict[str, Path]:
    project_dir = Path(__file__).resolve().parent
    root_dir = project_dir.parent
    output_dir = project_dir / "outputs" / dataset_name.lower()
    return {
        "project_dir": project_dir,
        "root_dir": root_dir,
        "data_dir": root_dir / "1_datacollection" / data_folder,
        "output_dir": output_dir,
        "targets_dir": output_dir / "targets",
        "mplconfig_dir": project_dir / ".mplconfig",
    }


def get_preprocessed_paths(output_name: str = "preprocessed") -> dict[str, Path]:
    project_dir = Path(__file__).resolve().parent
    root_dir = project_dir.parent
    output_dir = project_dir / "outputs" / output_name.lower()
    graph_dir = root_dir / "2_preprocess" / "data"
    return {
        "project_dir": project_dir,
        "root_dir": root_dir,
        "graph_dir": graph_dir,
        "output_dir": output_dir,
        "targets_dir": output_dir / "targets",
        "mplconfig_dir": project_dir / ".mplconfig",
    }


def load_here_data(data_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    traffic_path = _first_existing_path(
        data_dir,
        [
            "eval_data/new/road_traffic_eval.csv",
            "eval_data/road_traffic_eval.csv",
            "eval_data/road_traffic.csv",
            "timeseries_road_traffic.csv",
        ],
    )
    geometry_path = _first_existing_path(
        data_dir,
        [
            "eval_data/new/road_zipcode.csv",
            "eval_data/new/road_geometry_eval.csv",
            "eval_data/road_zipcode.csv",
            "eval_data/road_geometry_eval.csv",
            "road_geometry.csv",
        ],
    )
    speed_limits_path = _first_existing_path(
        data_dir,
        [
            "eval_data/new/road_speed_limits.csv",
            "eval_data/road_speed_limits.csv",
            "road_speed_limits.csv",
        ],
    )

    traffic = pd.read_csv(traffic_path, parse_dates=["timestamp"])
    geometry = pd.read_csv(geometry_path)
    speed_limits = pd.read_csv(speed_limits_path)

    merged = (
        traffic.merge(
            geometry[
                [
                    "road_id",
                    "road_name",
                    "functional_class",
                    "road_length_m",
                ]
            ],
            on="road_id",
            how="left",
            suffixes=("", "_geometry"),
        )
        .merge(
            speed_limits[["road_id", "speed_limit_mph"]],
            on="road_id",
            how="left",
        )
        .copy()
    )

    merged["hour"] = merged["timestamp"].dt.hour
    merged["weekday"] = merged["timestamp"].dt.dayofweek
    merged["day_name"] = merged["timestamp"].dt.day_name()

    return traffic, geometry, speed_limits, merged


def load_tomtom_data(data_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    intersections = pd.read_csv(
        _latest_matching_any(
            data_dir,
            [
                "houston_intersections_master_*.csv",
                "houston_intersections_master.csv",
            ],
        )
    )
    edges = pd.read_csv(
        _latest_matching_any(
            data_dir,
            [
                "houston_network_edges_*.csv",
                "houston_network_edges.csv",
            ],
        )
    )
    traffic = pd.read_csv(
        _latest_matching_any(
            data_dir,
            [
                "houston_traffic_timeseries_*.csv",
                "houston_traffic_master_*.csv",
                "houston_traffic_master.csv",
            ],
        ),
        parse_dates=["timestamp"],
    )
    heatmap_matches = list(data_dir.glob("houston_heatmap_data_*.csv"))
    heatmap = (
        pd.read_csv(max(heatmap_matches, key=lambda path: path.stat().st_mtime))
        if heatmap_matches
        else _build_tomtom_heatmap_from_traffic(traffic)
    )

    merged = (
        traffic.merge(
            intersections,
            left_on="location_id",
            right_on="id",
            how="left",
            suffixes=("", "_intersection"),
        )
        .merge(
            heatmap[
                [
                    "location_id",
                    "avg_congestion",
                    "max_congestion",
                    "congestion_std",
                    "avg_speed",
                    "avg_confidence",
                ]
            ],
            on="location_id",
            how="left",
        )
        .copy()
    )

    if "type" in merged.columns and "location_type" not in merged.columns:
        merged["location_type"] = merged["type"]
    elif "type_intersection" in merged.columns and "location_type" not in merged.columns:
        merged["location_type"] = merged["type_intersection"]

    merged["hour"] = merged["timestamp"].dt.hour
    merged["weekday"] = merged["timestamp"].dt.dayofweek
    merged["day_name"] = merged["timestamp"].dt.day_name()

    return intersections, edges, traffic, heatmap, merged


def load_preprocessed_graph(
    graph_dir: Path,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    graph_dir = Path(graph_dir)

    node_features = pd.DataFrame(np.load(graph_dir / "vertex_features.npy"))

    feature_names = pd.read_csv(graph_dir / "vertex_feature_names.csv")
    feature_name_col = (
        "feature_name" if "feature_name" in feature_names.columns else feature_names.columns[0]
    )
    node_features.columns = feature_names[feature_name_col].tolist()

    metadata = pd.read_csv(graph_dir / "vertex_metadata.csv")

    labels_array = np.load(graph_dir / "labels.npy")
    labels = pd.DataFrame({"label": labels_array})

    edge_index_array = np.load(graph_dir / "edge_index.npy")
    if edge_index_array.ndim != 2:
        raise ValueError(f"edge_index.npy should be 2D, got shape {edge_index_array.shape}")

    if edge_index_array.shape[0] == 2:
        edge_index = pd.DataFrame(edge_index_array.T, columns=["source", "target"])
    elif edge_index_array.shape[1] == 2:
        edge_index = pd.DataFrame(edge_index_array, columns=["source", "target"])
    else:
        raise ValueError(
            f"edge_index.npy should have shape (2, E) or (E, 2), got {edge_index_array.shape}"
        )

    edge_features_array = np.load(graph_dir / "edge_features.npy")
    edge_feature_names = pd.read_csv(graph_dir / "edge_feature_names.csv")
    edge_feature_name_col = (
        "feature_name"
        if "feature_name" in edge_feature_names.columns
        else edge_feature_names.columns[0]
    )

    if edge_features_array.ndim == 1:
        edge_features_array = edge_features_array.reshape(-1, 1)

    edge_features = pd.DataFrame(
        edge_features_array,
        columns=edge_feature_names[edge_feature_name_col].tolist(),
    )

    return node_features, metadata, labels, edge_index, edge_features

def build_missing_summary(merged: pd.DataFrame) -> pd.DataFrame:
    summary = pd.DataFrame(
        {
            "column": merged.columns,
            "null_count": merged.isna().sum().values,
            "null_pct": (merged.isna().mean() * 100).round(2).values,
        }
    )
    return summary.sort_values(["null_count", "column"], ascending=[False, True]).reset_index(drop=True)


def build_std_summary(merged: pd.DataFrame) -> pd.DataFrame:
    numeric = merged.select_dtypes(include="number")
    std = numeric.std(numeric_only=True).sort_values(ascending=False)
    return std.reset_index().rename(columns={"index": "column", 0: "std_dev"})


def build_cv_summary(merged: pd.DataFrame) -> pd.DataFrame:
    numeric = merged.select_dtypes(include="number")
    mean = numeric.mean(numeric_only=True)
    std = numeric.std(numeric_only=True)
    cv = std / mean.replace(0, pd.NA)
    cv = cv.dropna()
    cv = cv[cv.abs() != float("inf")]
    cv = cv.sort_values(ascending=False)
    return cv.reset_index().rename(columns={"index": "column", 0: "cv"})


def build_outlier_summary(merged: pd.DataFrame) -> pd.DataFrame:
    numeric = merged.select_dtypes(include="number")
    rows = []

    for column in numeric.columns:
        series = numeric[column].dropna()
        if series.empty:
            continue

        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1
        lower_bound = q1 - (1.5 * iqr)
        upper_bound = q3 + (1.5 * iqr)
        outlier_count = int(((series < lower_bound) | (series > upper_bound)).sum())

        rows.append(
            {
                "column": column,
                "outlier_count": outlier_count,
                "outlier_pct": round((outlier_count / len(series)) * 100, 2),
            }
        )

    return (
        pd.DataFrame(rows)
        .sort_values(["outlier_count", "column"], ascending=[False, True])
        .reset_index(drop=True)
    )


def build_day_coverage_summary(merged: pd.DataFrame, id_column: str) -> pd.DataFrame:
    return (
        merged.groupby("day_name", dropna=False)
        .agg(observations=(id_column, "size"))
        .reset_index()
        .sort_values("observations", ascending=False)
    )


def build_hour_coverage_summary(merged: pd.DataFrame, id_column: str) -> pd.DataFrame:
    return (
        merged.groupby("hour", dropna=False)
        .agg(observations=(id_column, "size"))
        .reset_index()
        .sort_values("hour")
    )


def format_timedelta(delta: object | None) -> str:
    if delta is None or pd.isna(delta):
        return "not available"

    total_seconds = pd.Timedelta(delta).total_seconds()
    if total_seconds < 60:
        return f"{total_seconds:.2f} seconds"
    if total_seconds < 3600:
        return f"{total_seconds / 60:.2f} minutes"
    return f"{total_seconds / 3600:.2f} hours"


def build_time_granularity_summary(
    data: pd.DataFrame,
    timestamp_column: str,
    entity_column: str,
) -> tuple[dict[str, object], pd.DataFrame]:
    timestamps = data[timestamp_column].dropna().sort_values()
    unique_timestamps = timestamps.drop_duplicates()
    global_deltas = unique_timestamps.diff().dropna()
    nonzero_global_deltas = global_deltas[global_deltas > pd.Timedelta(0)]

    entity_deltas: list[pd.Series] = []
    per_entity_unique = data.groupby(entity_column)[timestamp_column].nunique()
    for _, group in data.groupby(entity_column):
        deltas = (
            group[timestamp_column]
            .dropna()
            .sort_values()
            .drop_duplicates()
            .diff()
            .dropna()
        )
        deltas = deltas[deltas > pd.Timedelta(0)]
        if not deltas.empty:
            entity_deltas.append(deltas)

    entity_delta_series = (
        pd.concat(entity_deltas, ignore_index=True) if entity_deltas else pd.Series(dtype="timedelta64[ns]")
    )

    bucket_rows = []
    for label, freq in [("1-minute", "1min"), ("5-minute", "5min"), ("15-minute", "15min"), ("1-hour", "1h")]:
        bucket_counts = (
            data.assign(bucket=data[timestamp_column].dt.floor(freq))
            .groupby("bucket")
            .size()
            .reset_index(name="observations")
        )
        bucket_rows.append(
            {
                "bucket": label,
                "non_empty_bins": len(bucket_counts),
                "avg_observations": round(bucket_counts["observations"].mean(), 2),
                "max_observations": int(bucket_counts["observations"].max()),
            }
        )

    summary = {
        "min_timestamp": timestamps.min(),
        "max_timestamp": timestamps.max(),
        "overall_span": timestamps.max() - timestamps.min(),
        "row_count": len(data),
        "unique_timestamps": int(unique_timestamps.nunique()),
        "entities": int(data[entity_column].nunique()),
        "median_global_delta": nonzero_global_deltas.median() if not nonzero_global_deltas.empty else None,
        "median_entity_delta": entity_delta_series.median() if not entity_delta_series.empty else None,
        "median_timestamps_per_entity": int(per_entity_unique.median()),
        "max_timestamps_per_entity": int(per_entity_unique.max()),
    }
    bucket_summary = pd.DataFrame(bucket_rows)
    return summary, bucket_summary


def format_hour_label(hour: int) -> str:
    hour = int(hour)
    suffix = "AM" if hour < 12 else "PM"
    display_hour = hour % 12
    if display_hour == 0:
        display_hour = 12
    return f"{display_hour} {suffix}"


def build_target_correlation_summary(
    merged: pd.DataFrame,
    target_column: str,
    correlation_columns: list[str],
) -> pd.DataFrame:
    available = [column for column in correlation_columns if column in merged.columns and column != target_column]
    correlation_frame = merged[available + [target_column]].corr(numeric_only=True)[[target_column]].reset_index()
    correlation_frame = correlation_frame.rename(columns={"index": "column", target_column: "correlation_to_target"})
    correlation_frame = correlation_frame[correlation_frame["column"] != target_column]
    correlation_frame["abs_correlation"] = correlation_frame["correlation_to_target"].abs()
    return correlation_frame.sort_values("abs_correlation", ascending=False).reset_index(drop=True)


def save_plot(fig: Figure, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(output_path, dpi=160, bbox_inches="tight")
    plt.close(fig)


def plot_numeric_distribution(
    data: pd.DataFrame,
    column: str,
    title: str,
    xlabel: str,
    output_path: Path,
    bins: int = 30,
    kde: bool = True,
) -> None:
    plot_data = data[data[column].notna()]
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.histplot(data=plot_data, x=column, bins=bins, kde=kde, ax=ax)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Count")
    save_plot(fig, output_path)


def plot_target_boxplots(
    data: pd.DataFrame,
    target_specs: dict,
    title: str,
    output_path: Path,
) -> None:
    columns = list(target_specs.items())
    fig, axes = plt.subplots(len(columns), 1, figsize=(10, 3.5 * len(columns)))
    if len(columns) == 1:
        axes = [axes]

    for ax, (column, target_spec) in zip(axes, columns):
        plot_data = data[data[column].notna()]
        sns.boxplot(data=plot_data, x=column, ax=ax)
        ax.set_title(str(target_spec["label"]))
        ax.set_xlabel(str(target_spec["label"]))

    fig.suptitle(title)
    save_plot(fig, output_path)


def plot_categorical_distribution(
    data: pd.DataFrame,
    column: str,
    title: str,
    xlabel: str,
    output_path: Path,
    rotation: int = 0,
) -> None:
    plot_data = data[data[column].notna()]
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.countplot(data=plot_data, x=column, order=plot_data[column].value_counts().index, ax=ax)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Count")
    if rotation:
        ax.tick_params(axis="x", rotation=rotation)
    save_plot(fig, output_path)


def plot_hourly_observations(
    hourly_summary: pd.DataFrame,
    title: str,
    output_path: Path,
) -> None:
    plot_data = hourly_summary.copy()
    plot_data["hour_label"] = plot_data["hour"].apply(format_hour_label)
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.barplot(data=plot_data, x="hour_label", y="observations", ax=ax)
    ax.set_title(title)
    ax.set_xlabel("Hour of Day")
    ax.set_ylabel("Observations")
    ax.tick_params(axis="x", rotation=45)
    save_plot(fig, output_path)


def plot_hourly_traffic_trends(
    data: pd.DataFrame,
    metric_specs: list[tuple[str, str]],
    title: str,
    output_path: Path,
) -> None:
    available_metrics = [
        (column, label) for column, label in metric_specs if column in data.columns
    ]
    if not available_metrics:
        return

    hourly_summary = (
        data.groupby("hour", dropna=False)[[column for column, _ in available_metrics]]
        .mean(numeric_only=True)
        .reset_index()
        .sort_values("hour")
    )
    plot_data = hourly_summary.melt(
        id_vars="hour",
        var_name="metric",
        value_name="value",
    )
    label_map = {column: label for column, label in available_metrics}
    plot_data["metric_label"] = plot_data["metric"].map(label_map)
    plot_data["hour_label"] = plot_data["hour"].apply(format_hour_label)

    fig, ax = plt.subplots(figsize=(11, 6))
    sns.lineplot(
        data=plot_data,
        x="hour_label",
        y="value",
        hue="metric_label",
        marker="o",
        linewidth=2,
        ax=ax,
    )
    ax.set_title(title)
    ax.set_xlabel("Hour of Day")
    ax.set_ylabel("Average Value")
    ax.tick_params(axis="x", rotation=45)
    ax.legend(title="Metric")
    save_plot(fig, output_path)


def plot_time_bucket_counts(
    bucket_summary: pd.DataFrame,
    title: str,
    output_path: Path,
) -> None:
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(data=bucket_summary, x="bucket", y="non_empty_bins", ax=ax)
    ax.set_title(title)
    ax.set_xlabel("Aggregation Bin")
    ax.set_ylabel("Non-empty Time Bins")
    save_plot(fig, output_path)


def plot_missingness_heatmap(
    data: pd.DataFrame,
    title: str,
    output_path: Path,
) -> None:
    missing_pct = (
        data.isna()
        .mean()
        .mul(100)
        .sort_values(ascending=False)
        .rename("missing_pct")
        .to_frame()
    )

    height = max(7, 0.45 * len(missing_pct))
    fig, ax = plt.subplots(figsize=(9, height))
    sns.heatmap(
        missing_pct,
        cmap="YlOrRd",
        vmin=0,
        vmax=100,
        annot=True,
        fmt=".1f",
        annot_kws={"size": 9},
        linewidths=0.75,
        cbar_kws={"label": "Missing (%)"},
        ax=ax,
    )
    ax.set_title(title)
    ax.set_xlabel("")
    ax.set_ylabel("Column")
    save_plot(fig, output_path)


def plot_correlation_matrix(
    data: pd.DataFrame,
    title: str,
    output_path: Path,
) -> None:
    numeric = data.select_dtypes(include="number")
    correlation = numeric.corr(numeric_only=True)

    if correlation.empty:
        return

    size = max(10, 0.6 * len(correlation.columns))
    fig, ax = plt.subplots(figsize=(size, size))
    sns.heatmap(
        correlation,
        cmap="coolwarm",
        vmin=-1,
        vmax=1,
        center=0,
        square=True,
        annot=True,
        fmt=".2f",
        annot_kws={"size": 8},
        linewidths=0.75,
        linecolor="white",
        cbar_kws={"label": "Correlation"},
        ax=ax,
    )
    ax.set_title(title, pad=16)
    ax.tick_params(axis="x", rotation=45, labelsize=9)
    ax.tick_params(axis="y", rotation=0, labelsize=9)
    save_plot(fig, output_path)


def plot_label_distribution(
    labels: pd.Series,
    title: str,
    output_path: Path,
    label_names: list[str] | None = None,
) -> None:
    counts = labels.value_counts().sort_index()
    if label_names is None:
        plot_data = pd.DataFrame({"label": counts.index.astype(str), "count": counts.values})
    else:
        plot_data = pd.DataFrame(
            {
                "label": [label_names[index] for index in counts.index],
                "count": counts.values,
            }
        )

    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(data=plot_data, x="label", y="count", ax=ax)
    ax.set_title(title)
    ax.set_xlabel("Label")
    ax.set_ylabel("Nodes")
    save_plot(fig, output_path)


def plot_degree_distribution(
    edge_index: pd.DataFrame,
    num_nodes: int,
    title: str,
    output_path: Path,
) -> None:
    degrees = np.bincount(
        pd.concat([edge_index["source"], edge_index["target"]]).to_numpy(),
        minlength=num_nodes,
    )
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.histplot(degrees, bins=20, ax=ax)
    ax.set_title(title)
    ax.set_xlabel("Degree")
    ax.set_ylabel("Nodes")
    save_plot(fig, output_path)


def build_graph_network_summary(
    metadata: pd.DataFrame,
    labels: pd.DataFrame,
    edge_index: pd.DataFrame,
) -> tuple[dict[str, float], pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    num_nodes = len(metadata)
    adjacency = [set() for _ in range(num_nodes)]

    for source, target in edge_index[["source", "target"]].itertuples(index=False):
        source = int(source)
        target = int(target)
        if source == target:
            continue
        adjacency[source].add(target)
        adjacency[target].add(source)

    degrees = np.array([len(neighbors) for neighbors in adjacency])
    visited = np.zeros(num_nodes, dtype=bool)
    component_rows: list[dict[str, int]] = []

    for start in range(num_nodes):
        if visited[start]:
            continue
        stack = [start]
        visited[start] = True
        component_nodes = []

        while stack:
            node = stack.pop()
            component_nodes.append(node)
            for neighbor in adjacency[node]:
                if not visited[neighbor]:
                    visited[neighbor] = True
                    stack.append(neighbor)

        component_rows.append(
            {
                "component_id": len(component_rows),
                "size": len(component_nodes),
                "edge_volume": int(sum(degrees[component_nodes]) / 2),
            }
        )

    component_summary = pd.DataFrame(component_rows).sort_values("size", ascending=False).reset_index(drop=True)

    hub_summary = metadata.copy()
    hub_summary["node_index"] = np.arange(num_nodes)
    hub_summary["degree"] = degrees
    hub_summary["neighbor_avg_degree"] = [
        round(float(np.mean([degrees[neighbor] for neighbor in neighbors])), 2) if neighbors else 0.0
        for neighbors in adjacency
    ]
    if "label" in labels.columns:
        label_counts = []
        for neighbors in adjacency:
            if not neighbors:
                label_counts.append("none")
                continue
            neighbor_labels = labels.iloc[list(neighbors)]["label"].map({0: "free_flow", 1: "moderate", 2: "heavy", 3: "severe"})
            label_counts.append(neighbor_labels.value_counts().idxmax())
        hub_summary["dominant_neighbor_label"] = label_counts
    else:
        hub_summary["dominant_neighbor_label"] = "not available"
    hub_summary = hub_summary.sort_values(["degree", "neighbor_avg_degree"], ascending=[False, False]).reset_index(drop=True)

    neighborhood_summary = hub_summary.head(5)[
        ["node_index", "id", "name", "type", "degree", "neighbor_avg_degree", "dominant_neighbor_label"]
    ].copy()

    overview = {
        "component_count": int(len(component_summary)),
        "largest_component_size": int(component_summary.iloc[0]["size"]),
        "largest_component_pct": round((component_summary.iloc[0]["size"] / num_nodes) * 100, 2),
        "isolated_nodes": int((degrees == 0).sum()),
        "hub_degree_max": int(degrees.max()),
        "hub_degree_median": float(np.median(degrees)),
    }
    return overview, component_summary, hub_summary, neighborhood_summary


def plot_component_size_distribution(
    component_summary: pd.DataFrame,
    title: str,
    output_path: Path,
) -> None:
    plot_data = component_summary.copy()
    plot_data["component_label"] = plot_data["component_id"].apply(lambda value: f"C{value}")
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.barplot(data=plot_data, x="component_label", y="size", ax=ax)
    ax.set_title(title)
    ax.set_xlabel("Connected Component")
    ax.set_ylabel("Nodes")
    save_plot(fig, output_path)


def plot_top_hubs(
    hub_summary: pd.DataFrame,
    title: str,
    output_path: Path,
    top_k: int = 10,
) -> None:
    plot_data = hub_summary.head(top_k).copy().sort_values("degree")
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(data=plot_data, x="degree", y="name", hue="type", dodge=False, ax=ax)
    ax.set_title(title)
    ax.set_xlabel("Degree")
    ax.set_ylabel("Node")
    ax.legend(title="Type", loc="lower right")
    save_plot(fig, output_path)


def plot_spatial_metric(
    metadata: pd.DataFrame,
    values: pd.Series,
    title: str,
    color_label: str,
    output_path: Path,
) -> None:
    fig, ax = plt.subplots(figsize=(10, 7))
    scatter = ax.scatter(
        metadata["lon"],
        metadata["lat"],
        c=values,
        cmap="viridis",
        s=45,
        edgecolors="black",
        linewidths=0.3,
    )
    ax.set_title(title)
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    fig.colorbar(scatter, ax=ax, label=color_label)
    save_plot(fig, output_path)


def plot_feature_boxplots_by_label(
    data: pd.DataFrame,
    label_column: str,
    feature_specs: list[tuple[str, str]],
    title: str,
    output_path: Path,
) -> None:
    available = [(column, label) for column, label in feature_specs if column in data.columns]
    if not available:
        return

    fig, axes = plt.subplots(len(available), 1, figsize=(10, 4 * len(available)))
    if len(available) == 1:
        axes = [axes]

    for ax, (column, label) in zip(axes, available):
        sns.boxplot(data=data, x=label_column, y=column, ax=ax)
        ax.set_title(label)
        ax.set_xlabel("Congestion Label")
        ax.set_ylabel(label)

    fig.suptitle(title)
    save_plot(fig, output_path)


def ensure_output_dirs(
    output_dir: Path,
    targets_dir: Path,
    mplconfig_dir: Path | None = None,
) -> None:
    if mplconfig_dir is not None:
        mplconfig_dir.mkdir(exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)
    targets_dir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")
