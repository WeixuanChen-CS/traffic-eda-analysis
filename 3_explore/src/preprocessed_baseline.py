"""
preprocessed_baseline.py — Node-level ML baseline for congestion classification

This replaces the old edge-level baseline. The final training pipeline now
predicts congestion class per intersection vertex, so this baseline uses the
same unit of prediction:

    sample  = one intersection vertex
    X       = vertex_features.npy
    y       = congestion class derived from denormalized here_avg_jam_factor
    models  = Logistic Regression and Random Forest
    metrics = Accuracy, Macro F1, Weighted F1

The script runs four variants to match the training team's setup:
    1. binary, all features
    2. binary, no HERE features  (leakage-controlled)
    3. multiclass, all features
    4. multiclass, no HERE features  (leakage-controlled)

Outputs are written to:
    outputs/preprocessed_baseline/
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from utils import ensure_output_dirs, get_preprocessed_paths, load_preprocessed_graph

# Keep this consistent with Train-team6/config.json.
JAM_FEATURE_NAME = "here_avg_jam_factor"
HERE_FEATURE_PREFIX = "here_"
BINARY_THRESHOLD = 2.0
BINARY_LABEL_NAMES = ["free_flow", "congested"]

# Current training config uses 3 multiclass labels with lower-bound bins:
# 0: x < 6.0, 1: 6.0 <= x < 7.5, 2: x >= 7.5
MULTICLASS_BINS = [0.0, 6.0, 7.5, 10.0]
MULTICLASS_LABEL_NAMES = ["free_flow", "congested", "stopping"]

RANDOM_STATE = 42
TEST_SIZE = 0.25

PATHS = get_preprocessed_paths("preprocessed_baseline")
GRAPH_DIR = PATHS["graph_dir"]
OUTPUT_DIR = PATHS["output_dir"]
MODEL_DIR = OUTPUT_DIR
MPLCONFIG_DIR = PATHS["mplconfig_dir"]

os.environ.setdefault("MPLCONFIGDIR", str(MPLCONFIG_DIR))


@dataclass(frozen=True)
class BaselineTask:
    name: str
    task_mode: str
    drop_here_features: bool
    label_names: list[str]


def load_feature_minmax(graph_dir: Path) -> tuple[np.ndarray, np.ndarray]:
    """Load min/max arrays used to denormalize vertex features."""
    mins_path = graph_dir / "vertex_feature_mins.npy"
    maxs_path = graph_dir / "vertex_feature_maxs.npy"
    if not mins_path.exists() or not maxs_path.exists():
        raise FileNotFoundError(
            "Missing vertex_feature_mins.npy or vertex_feature_maxs.npy. "
            "These files are needed to derive labels from here_avg_jam_factor."
        )
    return np.load(mins_path), np.load(maxs_path)


def derive_labels_from_jam_factor(
    node_features: pd.DataFrame,
    feature_mins: np.ndarray,
    feature_maxs: np.ndarray,
    task_mode: str,
) -> tuple[pd.Series, pd.Series]:
    """
    Denormalize here_avg_jam_factor and convert it into binary or multiclass labels.

    vertex_features.npy is min-max normalized:
        x_norm = (x - min) / (max - min)
    so we recover:
        x = x_norm * (max - min) + min
    """
    if JAM_FEATURE_NAME not in node_features.columns:
        raise ValueError(
            f"Could not find {JAM_FEATURE_NAME!r} in vertex_feature_names.csv. "
            "The node-level baseline must use the same label source as training."
        )

    col_idx = node_features.columns.get_loc(JAM_FEATURE_NAME)
    col_min = feature_mins[col_idx]
    col_max = feature_maxs[col_idx]
    col_range = col_max - col_min if (col_max - col_min) > 0 else 1.0

    jam_factor = node_features[JAM_FEATURE_NAME].astype(float) * col_range + col_min

    if task_mode == "binary":
        labels = (jam_factor >= BINARY_THRESHOLD).astype(int)
    elif task_mode == "multiclass":
        labels_array = np.zeros(len(jam_factor), dtype=int)
        for i, value in enumerate(jam_factor):
            assigned = len(MULTICLASS_LABEL_NAMES) - 1
            for cls in range(len(MULTICLASS_LABEL_NAMES) - 1):
                if value < MULTICLASS_BINS[cls + 1]:
                    assigned = cls
                    break
            labels_array[i] = assigned
        labels = pd.Series(labels_array, index=node_features.index, name="label")
    else:
        raise ValueError(f"Unsupported task_mode: {task_mode}")

    return labels.rename("label"), jam_factor.rename("here_avg_jam_factor_raw")


def build_model_frame(
    node_features: pd.DataFrame,
    metadata: pd.DataFrame,
    feature_mins: np.ndarray,
    feature_maxs: np.ndarray,
    task: BaselineTask,
) -> tuple[pd.DataFrame, pd.Series, pd.DataFrame, pd.Series]:
    """Build X, y, and metadata for a node-level baseline task."""
    y, jam_factor = derive_labels_from_jam_factor(
        node_features=node_features,
        feature_mins=feature_mins,
        feature_maxs=feature_maxs,
        task_mode=task.task_mode,
    )

    X = node_features.copy()
    if task.drop_here_features:
        here_columns = [col for col in X.columns if col.startswith(HERE_FEATURE_PREFIX)]
        X = X.drop(columns=here_columns)

    meta = metadata.reset_index(drop=True).copy()
    meta["node_index"] = np.arange(len(meta))
    meta["here_avg_jam_factor_raw"] = jam_factor.reset_index(drop=True)

    return X, y, meta, jam_factor


def build_preprocessor(X: pd.DataFrame) -> ColumnTransformer:
    numeric_columns = X.select_dtypes(include=["number", "bool"]).columns.tolist()

    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )

    return ColumnTransformer(
        transformers=[
            ("num", numeric_pipeline, numeric_columns),
        ]
    )


def build_models(preprocessor: ColumnTransformer) -> dict[str, Pipeline]:
    return {
        "logistic_regression": Pipeline(
            steps=[
                ("preprocessor", preprocessor),
                (
                    "model",
                    LogisticRegression(
                        max_iter=2000,
                        class_weight="balanced",
                        random_state=RANDOM_STATE,
                    ),
                ),
            ]
        ),
        "random_forest": Pipeline(
            steps=[
                ("preprocessor", preprocessor),
                (
                    "model",
                    RandomForestClassifier(
                        n_estimators=300,
                        min_samples_leaf=2,
                        class_weight="balanced_subsample",
                        random_state=RANDOM_STATE,
                        n_jobs=-1,
                    ),
                ),
            ]
        ),
    }


def safe_train_test_split(
    X: pd.DataFrame,
    y: pd.Series,
    meta: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series, pd.DataFrame, pd.DataFrame, bool]:
    """Use stratification when every class has enough samples; otherwise fall back."""
    class_counts = y.value_counts()
    can_stratify = len(class_counts) > 1 and class_counts.min() >= 2
    stratify = y if can_stratify else None

    X_train, X_test, y_train, y_test, meta_train, meta_test = train_test_split(
        X,
        y,
        meta,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=stratify,
    )
    return X_train, X_test, y_train, y_test, meta_train, meta_test, can_stratify


def evaluate_and_save_predictions(
    X_train: pd.DataFrame,
    X_test: pd.DataFrame,
    y_train: pd.Series,
    y_test: pd.Series,
    meta_test: pd.DataFrame,
    models: dict[str, Pipeline],
    task: BaselineTask,
    output_dir: Path,
) -> dict[str, dict[str, float]]:
    metrics_summary: dict[str, dict[str, float]] = {}
    label_map = dict(enumerate(task.label_names))

    for model_name, model in models.items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

        metrics_summary[model_name] = {
            "accuracy": round(accuracy_score(y_test, y_pred), 4),
            "macro_f1": round(f1_score(y_test, y_pred, average="macro", zero_division=0), 4),
            "weighted_f1": round(f1_score(y_test, y_pred, average="weighted", zero_division=0), 4),
        }

        prediction_df = meta_test.reset_index(drop=True).copy()
        prediction_df["true_label"] = y_test.reset_index(drop=True)
        prediction_df["predicted_label"] = y_pred
        prediction_df["true_label_name"] = prediction_df["true_label"].map(label_map)
        prediction_df["predicted_label_name"] = prediction_df["predicted_label"].map(label_map)
        prediction_df["is_misclassified"] = prediction_df["true_label"] != prediction_df["predicted_label"]

        prediction_path = output_dir / f"{model_name}_predictions.csv"
        prediction_df.to_csv(prediction_path, index=False)

        present_labels = list(range(len(task.label_names)))
        report = classification_report(
            y_test,
            y_pred,
            labels=present_labels,
            target_names=task.label_names,
            digits=4,
            zero_division=0,
        )
        (output_dir / f"{model_name}_classification_report.txt").write_text(
            report,
            encoding="utf-8",
        )

        cm = confusion_matrix(y_test, y_pred, labels=present_labels)
        cm_df = pd.DataFrame(cm, index=task.label_names, columns=task.label_names)
        cm_df.to_csv(output_dir / f"{model_name}_confusion_matrix.csv")

    return metrics_summary


def write_task_summary(
    task: BaselineTask,
    X: pd.DataFrame,
    y: pd.Series,
    jam_factor: pd.Series,
    stratified: bool,
    metrics_summary: dict[str, dict[str, float]],
    output_dir: Path,
) -> None:
    label_counts = y.value_counts().sort_index()
    best_model_name = max(metrics_summary, key=lambda name: metrics_summary[name]["macro_f1"])

    lines = [
        f"# Node-Level Preprocessed Baseline: {task.name}",
        "",
        "## Purpose",
        "",
        "- This baseline is aligned with the final training task: node-level congestion classification.",
        "- Each row represents one Houston intersection vertex, not one edge.",
        "- Labels are derived from denormalized `here_avg_jam_factor`, matching the training scripts.",
        "- The models are non-graph ML baselines, so they do not use message passing or neighborhood aggregation.",
        "",
        "## Task Setup",
        "",
        f"- Task mode: `{task.task_mode}`",
        f"- HERE features dropped: `{task.drop_here_features}`",
        f"- Number of vertices: {len(y)}",
        f"- Number of input features: {X.shape[1]}",
        f"- Stratified split used: `{stratified}`",
        f"- Raw HERE jam factor range: {jam_factor.min():.3f} to {jam_factor.max():.3f}",
        "",
        "## Label Distribution",
        "",
    ]

    for label_id, count in label_counts.items():
        label_name = task.label_names[int(label_id)]
        pct = 100.0 * count / len(y)
        lines.append(f"- {label_id} `{label_name}`: {count} ({pct:.1f}%)")

    lines.extend([
        "",
        "## Models Compared",
        "",
        "- Logistic Regression",
        "- Random Forest",
        "",
        "## Test Metrics",
        "",
    ])

    for model_name, metrics in metrics_summary.items():
        lines.extend([
            f"### {model_name}",
            "",
            f"- Accuracy: {metrics['accuracy']}",
            f"- Macro F1: {metrics['macro_f1']}",
            f"- Weighted F1: {metrics['weighted_f1']}",
            "",
        ])

    lines.extend([
        "## Best Model",
        "",
        f"- Selected best model by Macro F1: `{best_model_name}`",
        "",
        "## Notes",
        "",
        "- The `no_here` variants are the leakage-controlled baselines because the label itself comes from HERE jam factor.",
        "- Prediction files include node metadata, true labels, predicted labels, and a misclassification flag.",
    ])

    (output_dir / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_task(
    task: BaselineTask,
    node_features: pd.DataFrame,
    metadata: pd.DataFrame,
    feature_mins: np.ndarray,
    feature_maxs: np.ndarray,
) -> dict[str, dict[str, float]]:
    task_output_dir = MODEL_DIR / task.name
    task_output_dir.mkdir(parents=True, exist_ok=True)

    X, y, meta, jam_factor = build_model_frame(
        node_features=node_features,
        metadata=metadata,
        feature_mins=feature_mins,
        feature_maxs=feature_maxs,
        task=task,
    )

    X_train, X_test, y_train, y_test, meta_train, meta_test, stratified = safe_train_test_split(
        X, y, meta
    )

    preprocessor = build_preprocessor(X)
    models = build_models(preprocessor)

    metrics_summary = evaluate_and_save_predictions(
        X_train=X_train,
        X_test=X_test,
        y_train=y_train,
        y_test=y_test,
        meta_test=meta_test,
        models=models,
        task=task,
        output_dir=task_output_dir,
    )

    write_task_summary(
        task=task,
        X=X,
        y=y,
        jam_factor=jam_factor,
        stratified=stratified,
        metrics_summary=metrics_summary,
        output_dir=task_output_dir,
    )

    return metrics_summary


def write_overall_summary(results: dict[str, dict[str, dict[str, float]]]) -> None:
    rows = []
    for task_name, model_metrics in results.items():
        for model_name, metrics in model_metrics.items():
            rows.append(
                {
                    "task": task_name,
                    "model": model_name,
                    "accuracy": metrics["accuracy"],
                    "macro_f1": metrics["macro_f1"],
                    "weighted_f1": metrics["weighted_f1"],
                }
            )

    summary_df = pd.DataFrame(rows).sort_values(["task", "macro_f1"], ascending=[True, False])
    summary_df.to_csv(MODEL_DIR / "overall_metrics.csv", index=False)

    lines = [
        "# Overall Node-Level Baseline Summary",
        "",
        "This file summarizes the revised Explore baseline after aligning it with the final training objective.",
        "The old edge-level baseline has been replaced with node-level congestion classification.",
        "",
        "| Task | Model | Accuracy | Macro F1 | Weighted F1 |",
        "|---|---:|---:|---:|---:|",
    ]
    for _, row in summary_df.iterrows():
        lines.append(
            f"| {row['task']} | {row['model']} | {row['accuracy']:.4f} | "
            f"{row['macro_f1']:.4f} | {row['weighted_f1']:.4f} |"
        )
    lines.append("")
    (MODEL_DIR / "summary.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    ensure_output_dirs(OUTPUT_DIR, MODEL_DIR, MPLCONFIG_DIR)

    node_features, metadata, _, edge_index, _ = load_preprocessed_graph(GRAPH_DIR)
    feature_mins, feature_maxs = load_feature_minmax(GRAPH_DIR)

    tasks = [
        BaselineTask("binary_all_features", "binary", False, BINARY_LABEL_NAMES),
        BaselineTask("binary_no_here", "binary", True, BINARY_LABEL_NAMES),
        BaselineTask("multiclass_all_features", "multiclass", False, MULTICLASS_LABEL_NAMES),
        BaselineTask("multiclass_no_here", "multiclass", True, MULTICLASS_LABEL_NAMES),
    ]

    results = {}
    for task in tasks:
        print(f"Running {task.name}...")
        results[task.name] = run_task(
            task=task,
            node_features=node_features,
            metadata=metadata,
            feature_mins=feature_mins,
            feature_maxs=feature_maxs,
        )

    write_overall_summary(results)
    print(f"Wrote node-level preprocessed baseline outputs to {MODEL_DIR}")


if __name__ == "__main__":
    main()
