import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import confusion_matrix

from utils import ensure_output_dirs, get_preprocessed_paths, save_plot

# Node-level misclassification analysis for the revised preprocessed baseline.
# This script reads prediction files produced by preprocessed_baseline.py after
# the baseline was aligned with the final training objective: vertex-level
# congestion classification.

PATHS = get_preprocessed_paths("preprocessed_misclassification")
OUTPUT_DIR = PATHS["output_dir"]
MISCLASS_DIR = OUTPUT_DIR
MODEL_DIR = get_preprocessed_paths("preprocessed_baseline")["output_dir"]
MPLCONFIG_DIR = PATHS["mplconfig_dir"]

os.environ.setdefault("MPLCONFIGDIR", str(MPLCONFIG_DIR))

TASK_LABELS = {
    "binary": ["free_flow", "congested"],
    "multiclass": ["free_flow", "congested", "stopping"],
}


def infer_task_name(path) -> str:
    """Return the baseline task folder name, e.g. binary_no_here."""
    return path.parent.name


def infer_model_name(path) -> str:
    """Return model name from a prediction filename."""
    return path.stem.replace("_predictions", "")


def infer_task_mode(task_name: str, prediction_df: pd.DataFrame) -> str:
    """Infer whether the task is binary or multiclass."""
    if task_name.startswith("binary"):
        return "binary"
    if task_name.startswith("multiclass"):
        return "multiclass"

    n_labels = int(max(prediction_df["true_label"].max(), prediction_df["predicted_label"].max()) + 1)
    return "binary" if n_labels <= 2 else "multiclass"


def get_prediction_files() -> list[tuple[str, str, pd.DataFrame]]:
    """
    Find prediction files from the revised node-level baseline.

    Expected layout:
        outputs/preprocessed_baseline/
            binary_no_here/logistic_regression_predictions.csv
            binary_no_here/random_forest_predictions.csv
            multiclass_no_here/logistic_regression_predictions.csv
            ...

    For the main report, the no-HERE variants are most important because they
    are leakage-controlled. If no no-HERE files exist, the function falls back
    to all prediction files.
    """
    no_here_files = sorted(MODEL_DIR.glob("*_no_here/*_predictions.csv"))
    files = no_here_files if no_here_files else sorted(MODEL_DIR.glob("*/*_predictions.csv"))

    outputs = []
    for path in files:
        task_name = infer_task_name(path)
        model_name = infer_model_name(path)
        full_name = f"{task_name}_{model_name}"
        outputs.append((task_name, full_name, pd.read_csv(path)))

    return outputs


def get_label_names(task_mode: str, prediction_df: pd.DataFrame) -> list[str]:
    label_names = TASK_LABELS.get(task_mode, [])
    max_label = int(max(prediction_df["true_label"].max(), prediction_df["predicted_label"].max()))

    if len(label_names) > max_label:
        return label_names

    # Fallback if a future task uses different labels.
    return [str(i) for i in range(max_label + 1)]


def build_misclassified_nodes(prediction_df: pd.DataFrame) -> pd.DataFrame:
    """Return only misclassified vertices, with useful columns first."""
    misclassified = prediction_df[prediction_df["is_misclassified"]].copy()

    preferred_columns = [
        "node_id",
        "id",
        "name",
        "type",
        "lat",
        "lon",
        "true_label",
        "predicted_label",
        "true_label_name",
        "predicted_label_name",
        "here_avg_jam_factor",
        "is_misclassified",
    ]
    existing = [col for col in preferred_columns if col in misclassified.columns]
    remaining = [col for col in misclassified.columns if col not in existing]
    return misclassified[existing + remaining].reset_index(drop=True)


def build_misclassification_pair_summary(prediction_df: pd.DataFrame) -> pd.DataFrame:
    misclassified = prediction_df[prediction_df["is_misclassified"]].copy()

    if misclassified.empty:
        return pd.DataFrame(
            columns=["true_label_name", "predicted_label_name", "count"]
        )

    return (
        misclassified.groupby(["true_label_name", "predicted_label_name"], dropna=False)
        .size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
        .reset_index(drop=True)
    )


def build_node_type_summary(prediction_df: pd.DataFrame) -> pd.DataFrame:
    if "type" not in prediction_df.columns:
        return pd.DataFrame(columns=["type", "total_nodes", "misclassified_nodes", "error_rate"])

    grouped = (
        prediction_df.groupby("type", dropna=False)
        .agg(
            total_nodes=("is_misclassified", "size"),
            misclassified_nodes=("is_misclassified", "sum"),
        )
        .reset_index()
    )
    grouped["error_rate"] = (
        grouped["misclassified_nodes"] / grouped["total_nodes"]
    ).round(4)
    return grouped.sort_values(
        ["misclassified_nodes", "error_rate"], ascending=[False, False]
    ).reset_index(drop=True)


def plot_confusion_matrix_figure(
    prediction_df: pd.DataFrame,
    display_name: str,
    label_names: list[str],
    normalize: bool,
    output_path,
) -> None:
    y_true = prediction_df["true_label"]
    y_pred = prediction_df["predicted_label"]
    labels = list(range(len(label_names)))

    cm = confusion_matrix(y_true, y_pred, labels=labels)

    if normalize:
        cm_plot = cm.astype(float) / cm.sum(axis=1, keepdims=True)
        cm_plot = np.nan_to_num(cm_plot)
        fmt = ".2f"
        title = f"{display_name} Confusion Matrix (Row Normalized)"
    else:
        cm_plot = cm
        fmt = "d"
        title = f"{display_name} Confusion Matrix (Counts)"

    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(
        cm_plot,
        annot=True,
        fmt=fmt,
        cmap="Blues",
        xticklabels=label_names,
        yticklabels=label_names,
        cbar=True,
        ax=ax,
    )
    ax.set_title(title)
    ax.set_xlabel("Predicted Label")
    ax.set_ylabel("True Label")
    save_plot(fig, output_path)


def plot_top_misclassification_pairs(
    pair_summary: pd.DataFrame,
    display_name: str,
    output_path,
    top_k: int = 10,
) -> None:
    if pair_summary.empty:
        return

    plot_data = pair_summary.head(top_k).copy()
    plot_data["pair"] = (
        plot_data["true_label_name"] + " → " + plot_data["predicted_label_name"]
    )
    plot_data = plot_data.sort_values("count", ascending=True)

    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(data=plot_data, x="count", y="pair", ax=ax)
    ax.set_title(f"{display_name} Top Misclassification Pairs")
    ax.set_xlabel("Node Count")
    ax.set_ylabel("True → Predicted")
    save_plot(fig, output_path)


def plot_error_by_node_type(
    type_summary: pd.DataFrame,
    display_name: str,
    output_path,
    top_k: int = 10,
) -> None:
    if type_summary.empty:
        return

    plot_data = type_summary.head(top_k).copy()
    plot_data = plot_data.sort_values("misclassified_nodes", ascending=True)

    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(data=plot_data, x="misclassified_nodes", y="type", ax=ax)
    ax.set_title(f"{display_name} Misclassified Nodes by Intersection Type")
    ax.set_xlabel("Misclassified Node Count")
    ax.set_ylabel("Intersection Type")
    save_plot(fig, output_path)


def plot_spatial_errors(
    prediction_df: pd.DataFrame,
    display_name: str,
    output_path,
) -> None:
    needed = {"lat", "lon", "is_misclassified"}
    if not needed.issubset(prediction_df.columns):
        return

    plot_data = prediction_df.copy()
    plot_data["status"] = np.where(
        plot_data["is_misclassified"], "Misclassified", "Correct"
    )

    fig, ax = plt.subplots(figsize=(10, 7))
    sns.scatterplot(
        data=plot_data,
        x="lon",
        y="lat",
        hue="status",
        style="status",
        s=55,
        edgecolor="black",
        linewidth=0.3,
        ax=ax,
    )
    ax.set_title(f"{display_name} Spatial Distribution of Prediction Errors")
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    ax.legend(title="Prediction Status")
    save_plot(fig, output_path)


def write_task_summary(
    display_name: str,
    prediction_df: pd.DataFrame,
    pair_summary: pd.DataFrame,
    type_summary: pd.DataFrame,
    misclassified_nodes: pd.DataFrame,
) -> list[str]:
    total_nodes = len(prediction_df)
    total_misclassified = int(prediction_df["is_misclassified"].sum())
    misclassified_pct = round((total_misclassified / total_nodes) * 100, 2) if total_nodes else 0.0

    lines = [
        f"## {display_name}",
        "",
        f"- Total evaluated nodes: {total_nodes}",
        f"- Misclassified nodes: {total_misclassified}",
        f"- Misclassified percentage: {misclassified_pct}%",
        "",
        "### Most Frequent Misclassification Pairs",
        "",
    ]

    if pair_summary.empty:
        lines.append("- No misclassifications found.")
    else:
        for row in pair_summary.head(10).itertuples(index=False):
            lines.append(
                f"- `{row.true_label_name} -> {row.predicted_label_name}`: {row.count}"
            )

    lines.extend(["", "### Node Types with Most Misclassifications", ""])

    if type_summary.empty:
        lines.append("- Node type summary not available.")
    else:
        for row in type_summary.head(10).itertuples(index=False):
            lines.append(
                f"- `{row.type}`: {int(row.misclassified_nodes)} / "
                f"{int(row.total_nodes)} nodes misclassified "
                f"({row.error_rate:.1%})"
            )

    lines.extend(["", "### Example Misclassified Nodes", ""])

    if misclassified_nodes.empty:
        lines.append("- No misclassified nodes.")
    else:
        for row in misclassified_nodes.head(10).itertuples(index=False):
            node_name = getattr(row, "name", "unknown")
            true_label = getattr(row, "true_label_name", "unknown")
            pred_label = getattr(row, "predicted_label_name", "unknown")
            lines.append(f"- `{node_name}`: true `{true_label}`, predicted `{pred_label}`")

    lines.append("")
    return lines


def main() -> None:
    ensure_output_dirs(OUTPUT_DIR, MISCLASS_DIR, MPLCONFIG_DIR)

    prediction_files = get_prediction_files()
    if not prediction_files:
        raise FileNotFoundError(
            "No prediction files found. Run preprocessed_baseline.py first."
        )

    overall_lines = [
        "# Node-Level Misclassification Summary",
        "",
        "This file summarizes prediction errors from the revised node-level baseline.",
        "The analysis is node-level because the final training objective is intersection-level congestion classification.",
        "The script prioritizes `no_here` prediction files because they are leakage-controlled.",
        "",
    ]

    for task_name, display_name, prediction_df in prediction_files:
        task_mode = infer_task_mode(task_name, prediction_df)
        label_names = get_label_names(task_mode, prediction_df)

        pair_summary = build_misclassification_pair_summary(prediction_df)
        type_summary = build_node_type_summary(prediction_df)
        misclassified_nodes = build_misclassified_nodes(prediction_df)

        pair_summary.to_csv(
            MISCLASS_DIR / f"{display_name}_misclassification_pairs.csv",
            index=False,
        )
        type_summary.to_csv(
            MISCLASS_DIR / f"{display_name}_node_type_errors.csv",
            index=False,
        )
        misclassified_nodes.to_csv(
            MISCLASS_DIR / f"{display_name}_misclassified_nodes.csv",
            index=False,
        )

        plot_confusion_matrix_figure(
            prediction_df,
            display_name,
            label_names,
            normalize=False,
            output_path=MISCLASS_DIR / f"{display_name}_confusion_matrix_counts.png",
        )
        plot_confusion_matrix_figure(
            prediction_df,
            display_name,
            label_names,
            normalize=True,
            output_path=MISCLASS_DIR / f"{display_name}_confusion_matrix_normalized.png",
        )
        plot_top_misclassification_pairs(
            pair_summary,
            display_name,
            MISCLASS_DIR / f"{display_name}_top_misclassification_pairs.png",
        )
        plot_error_by_node_type(
            type_summary,
            display_name,
            MISCLASS_DIR / f"{display_name}_node_type_errors.png",
        )
        plot_spatial_errors(
            prediction_df,
            display_name,
            MISCLASS_DIR / f"{display_name}_spatial_errors.png",
        )

        overall_lines.extend(
            write_task_summary(
                display_name,
                prediction_df,
                pair_summary,
                type_summary,
                misclassified_nodes,
            )
        )

    (MISCLASS_DIR / "summary.md").write_text(
        "\n".join(overall_lines) + "\n",
        encoding="utf-8",
    )

    print(f"Wrote preprocessed misclassification outputs to {MISCLASS_DIR}")


if __name__ == "__main__":
    main()
