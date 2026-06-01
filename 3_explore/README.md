# Traffic Data Exploratory Analysis

This repository contains the exploratory data analysis (EDA) component of a team-based traffic analytics project developed for a Big Data Analytics course.

The full project was divided across multiple subgroups, including data collection, preprocessing, exploratory analysis, baseline modeling, and final modeling. This repository focuses on the EDA component, which was completed collaboratively by a two-person EDA team.

The EDA work includes HERE data exploration, TomTom data exploration, preprocessed graph exploration, node-level baseline modeling support, and misclassification analysis.

The preprocessed graph baseline was revised to align with the final training objective: **intersection-level congestion classification**. Each preprocessed graph sample is treated as a Houston intersection vertex, and the baseline models predict the congestion class of each vertex rather than classifying road edges.

---

## Project Context

This project analyzes traffic-related datasets to support downstream congestion prediction. The overall workflow included collecting and organizing traffic datasets, preprocessing road network data, exploring traffic features, building baseline models, and developing downstream graph-based modeling approaches.

This repository only includes the EDA-related component of the larger project. The final downstream modeling component was handled by a separate project subgroup and is not included here.

---

## Contribution Note

The EDA component was completed collaboratively by Edwin Kuruvila and Weixuan Chen as a two-person EDA team. Some files were developed or revised jointly, while other scripts were primarily owned by one team member.

This repository is shared to demonstrate my contribution to the EDA portion of the larger team project. My work focused mainly on preprocessed graph analysis, node-level baseline modeling, leakage-controlled baseline experiments, misclassification analysis, workflow organization, and report development.

---

## Team Contributions

### Edwin Kuruvila

Primary contributions included:

* HERE data exploration
* TomTom data exploration
* Target-specific analysis for HERE and TomTom traffic variables
* Preprocessed graph exploration
* Dataset schema and exploration documentation

Files worked on:

* `docs/dataExploration.md`
* `docs/erd.md`
* `src/here_eda.py`
* `src/here_targets.py`
* `src/tomtom_eda.py`
* `src/tomtom_targets.py`
* `src/preprocessed_eda.py`
* `src/utils.py`

### Weixuan Chen

Primary contributions included:

* Preprocessed graph baseline modeling
* Node-level congestion classification baseline
* Leakage-controlled no-HERE baseline experiments
* Misclassification analysis
* EDA report writing and organization
* Main workflow execution script

Files worked on:

* `docs/dataExploration.md`
* `docs/erd.md`
* `docs/Traffic-Team2-Exploration-Phase1-Report.pdf`
* `src/preprocessed_baseline.py`
* `src/preprocessed_misclassification.py`
* `src/run_all.py`
* `src/utils.py`

---

## Project Structure

```text
traffic-eda-analysis/
├── 3_explore/
│   ├── docs/
│   │   ├── dataExploration.md
│   │   ├── erd.md
│   │   └── Traffic-Team2-Exploration-Phase1-Report.pdf
│   ├── outputs/
│   │   ├── here/
│   │   ├── tomtom/
│   │   ├── preprocessed/
│   │   ├── preprocessed_baseline/
│   │   └── preprocessed_misclassification/
│   ├── src/
│   │   ├── here_eda.py
│   │   ├── here_targets.py
│   │   ├── tomtom_eda.py
│   │   ├── tomtom_targets.py
│   │   ├── preprocessed_eda.py
│   │   ├── preprocessed_baseline.py
│   │   ├── preprocessed_misclassification.py
│   │   ├── run_all.py
│   │   └── utils.py
│   ├── README.md
│   └── requirements.txt
└── README.md
```

---

## Analysis Tracks

This EDA component covers three main analysis tracks:

### 1. HERE Data Exploration

The HERE analysis focuses on understanding traffic-related variables from the HERE dataset, including target distributions, missing values, feature quality, and possible relationships with congestion outcomes.

Main scripts:

* `src/here_eda.py`: main exploratory analysis for the HERE dataset
* `src/here_targets.py`: target-specific analysis for HERE traffic variables

### 2. TomTom Data Exploration

The TomTom analysis explores traffic variables from the TomTom dataset and compares their structure and coverage with the broader project objective.

Main scripts:

* `src/tomtom_eda.py`: main exploratory analysis for the TomTom dataset
* `src/tomtom_targets.py`: target-specific analysis for TomTom traffic variables

### 3. Preprocessed Graph Exploration and Baseline Analysis

The preprocessed graph analysis focuses on the graph-structured data generated from the preprocessing pipeline. This includes graph structure, node features, label distributions, baseline classification models, and misclassification diagnostics.

Main scripts:

* `src/preprocessed_eda.py`: explores graph structure, connected components, hubs, feature distributions, label distributions, and spatial patterns
* `src/preprocessed_baseline.py`: trains traditional machine learning baseline models for node-level congestion classification
* `src/preprocessed_misclassification.py`: analyzes prediction errors from the baseline models

---

## Scripts

### HERE Scripts

* `src/here_eda.py`

  Performs general exploratory analysis for the HERE dataset, including summary statistics, feature distributions, missingness checks, and output generation.

* `src/here_targets.py`

  Performs target-specific exploration for HERE traffic variables, including congestion-related target distributions and diagnostic summaries.

### TomTom Scripts

* `src/tomtom_eda.py`

  Performs general exploratory analysis for the TomTom dataset, including feature summaries, missingness checks, and visualization outputs.

* `src/tomtom_targets.py`

  Performs target-specific exploration for TomTom traffic variables.

### Preprocessed Graph Scripts

* `src/preprocessed_eda.py`

  Performs exploratory analysis of the preprocessed graph data. This includes graph structure, connected components, hub nodes, node feature distributions, label distributions, and spatial enrichment.

* `src/preprocessed_baseline.py`

  Builds node-level traditional machine learning baselines for congestion classification. Each row represents one intersection vertex. Labels are derived from denormalized HERE average jam factor, matching the final training task.

  The script compares Logistic Regression and Random Forest models under both all-feature and leakage-controlled no-HERE settings.

* `src/preprocessed_misclassification.py`

  Performs node-level misclassification analysis based on the baseline prediction outputs. It summarizes true-to-predicted error pairs, misclassified intersection nodes, node types with higher error rates, confusion matrices, and spatial error plots.

* `src/run_all.py`

  Main workflow script for running the exploration and baseline analysis pipeline.

* `src/utils.py`

  Shared utility functions for data loading, summaries, plotting, and reusable analysis logic.

---

## Documentation

* `docs/dataExploration.md`

  Contains EDA checklist items, exploration notes, and target ideas.

* `docs/erd.md`

  Contains inferred schema notes and dataset relationship documentation.

* `docs/Traffic-Team2-Exploration-Phase1-Report.pdf`

  Submitted EDA report for the project.

---

## Output Structure

All generated outputs are stored under `outputs/`.

```text
outputs/
├── here/
├── tomtom/
├── preprocessed/
├── preprocessed_baseline/
└── preprocessed_misclassification/
```

### HERE Outputs

`outputs/here/` contains generated HERE exploratory outputs, including summary files, distribution plots, missingness diagnostics, and target-related visualizations.

### TomTom Outputs

`outputs/tomtom/` contains generated TomTom exploratory outputs, including summary files, distribution plots, missingness diagnostics, and target-related visualizations.

### Preprocessed Graph Outputs

`outputs/preprocessed/` contains exploratory outputs for the preprocessed graph data, including graph structure summaries, feature distributions, node label summaries, and spatial visualizations.

### Baseline Outputs

`outputs/preprocessed_baseline/` contains outputs from the node-level baseline modeling script.

The baseline script generates outputs for four task variants:

* `binary_all_features/`
* `binary_no_here/`
* `multiclass_all_features/`
* `multiclass_no_here/`

The `no_here` variants remove HERE-derived features before model training. These are the leakage-controlled baselines because the target label is derived from HERE average jam factor.

Example baseline output files include:

* `summary.md`
* `overall_metrics.csv`
* `logistic_regression_predictions.csv`
* `random_forest_predictions.csv`
* `logistic_regression_classification_report.txt`
* `random_forest_classification_report.txt`
* `logistic_regression_confusion_matrix.csv`
* `random_forest_confusion_matrix.csv`

### Misclassification Outputs

`outputs/preprocessed_misclassification/` contains node-level baseline error analysis outputs.

Example misclassification output files include:

* `summary.md`
* misclassified node CSV files
* confusion matrix plots
* node-type error summaries
* spatial error plots

The misclassification script prioritizes the `no_here` prediction files because they are the leakage-controlled versions.

---

## Method Notes

* The HERE and TomTom datasets are treated as provider-generated structured datasets rather than informal web-scraped sources.
* For these datasets, reliability assessment focuses on join coverage, missingness, invalid-value checks, consistency checks, and summary diagnostics.
* The preprocessed graph workflow uses preprocess outputs from `../2_preprocess/data/`.
* The revised preprocessed baseline is aligned with the final training objective: node-level congestion classification.
* Each baseline sample is one Houston intersection vertex.
* The node-level labels are derived from denormalized `here_avg_jam_factor`, consistent with the training group’s node classification pipeline.
* The baseline models are non-graph models, so they do not use message passing or neighborhood aggregation.
* The no-HERE baseline removes HERE-derived features to reduce label leakage risk.
* `src/preprocessed_eda.py` focuses on graph structure and feature exploration.
* `src/preprocessed_baseline.py` provides simple non-graph machine learning reference models.
* `src/preprocessed_misclassification.py` explains where the non-graph baseline models make mistakes.

---

## Main Outputs

Examples of generated artifacts include:

* Summary markdown files
* Correlation matrices
* Missingness plots
* Target distribution plots
* Network plots
* Baseline metrics
* Classification reports
* Confusion matrices
* Misclassification summaries
* Spatial error visualizations

---

## Setup

Navigate to the EDA project folder:

```bash
cd 3_explore
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

---

## Running the Analysis

To run the full EDA workflow:

```bash
python src/run_all.py
```

To run individual scripts:

```bash
python src/here_eda.py
python src/here_targets.py
python src/tomtom_eda.py
python src/tomtom_targets.py
python src/preprocessed_eda.py
python src/preprocessed_baseline.py
python src/preprocessed_misclassification.py
```

---

## Notes on Data Availability

The original raw and preprocessed datasets are not included in this repository if they are too large or subject to course/project sharing restrictions.

The scripts assume that required input data files are available in the expected project directories, especially the preprocessing outputs under:

```text
../2_preprocess/data/
```

If the data files are not available, the scripts may need path adjustments before running.

---

## Repository Cleanup Notes

The following local or generated files should generally not be committed to GitHub:

```text
__pycache__/
*.pyc
.mplconfig/
.venv/
.DS_Store
```

These can be added to `.gitignore` to keep the repository clean.

---

## Summary

This repository presents the EDA portion of a larger traffic analytics project. The work supports downstream congestion prediction by examining HERE and TomTom traffic datasets, exploring preprocessed graph structures, building simple node-level baseline models, and analyzing where those baseline models make classification mistakes.

The EDA work was completed collaboratively by a two-person EDA team, with my primary contributions focused on preprocessed graph baseline modeling, misclassification analysis, workflow organization, and report development.
