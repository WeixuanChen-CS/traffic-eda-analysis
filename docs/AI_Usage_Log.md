# AI Usage Log / Prompt Record

This document summarizes how AI tools were used during the Explore-team work. AI assistance was used mainly for brainstorming, debugging, code organization, wording revision, and report polishing. Final decisions, code execution, result validation, and report integration were completed by the team members.

## 1. Understanding the Updated Training Objective

**Prompt used:**

> The training team changed the final model objective. It is now node-level congestion classification instead of link prediction. Please help us understand how the Explore baseline should be revised so that it aligns with the final training task.

**Purpose:**

We used AI to help reason about the mismatch between the old edge-level Explore baseline and the updated node-level training objective.

**Outcome:**

The Explore baseline was revised from edge-level classification to node-level congestion classification. Each sample is now one Houston intersection node, and the target label is derived from denormalized HERE average jam factor to match the training team's node-classification setup.

---

## 2. Revising the Simple Baseline Model

**Prompt used:**

> Help rewrite our `preprocessed_baseline.py` so that it uses node-level vertex features instead of edge features. The model should be a simple ML baseline using Logistic Regression and Random Forest, and it should support both binary and multiclass congestion classification.

**Purpose:**

We used AI to help restructure the baseline script after confirming that the final training task was node-level prediction.

**Outcome:**

The revised baseline uses:
- `vertex_features.npy` as node-level input features
- denormalized `here_avg_jam_factor` as the label source
- Logistic Regression and Random Forest as simple non-graph baselines
- accuracy, macro-F1, and weighted-F1 as evaluation metrics

We also added both all-feature and no-HERE versions. The no-HERE version removes HERE-derived features to reduce label leakage risk.

---

## 3. Revising Misclassification Analysis

**Prompt used:**

> Our baseline is now node-level instead of edge-level. Help revise `preprocessed_misclassification.py` so it reads the new node-level prediction files and summarizes misclassified nodes, error pairs, node types, confusion matrices, and spatial error plots.

**Purpose:**

We used AI to help update the error-analysis workflow so that it matched the revised baseline.

**Outcome:**

The revised misclassification analysis now reports:
- total misclassified nodes
- most frequent true-label to predicted-label error pairs
- node types with higher error rates
- example misclassified intersections
- confusion matrix plots
- spatial error plots

This helped us identify that many baseline errors occur around highway interchanges and major avenue intersections.

---

## 4. Understanding HERE and TomTom EDA Results

**Prompt used:**

> Explain what `here_eda.py`, `here_targets.py`, `tomtom_eda.py`, and `tomtom_targets.py` do, and summarize the main results from their output summaries.

**Purpose:**

We used AI to help organize the interpretation of the EDA outputs and prepare explanations for the report and presentation.

**Outcome:**

The team summarized the main HERE and TomTom findings:
- HERE core traffic variables are structurally clean, but `speed_limit_mph` and `confidence` have high missingness.
- TomTom updated data has complete joins, no invalid traffic values, and improved time coverage.
- HERE `jam_factor` is a strong congestion-severity signal.
- TomTom `congestion_percent` is the most irregular and outlier-heavy target.

---

## 5. Interpreting Preprocessed Graph EDA

**Prompt used:**

> Explain what `preprocessed_eda.py` does and what the graph EDA results mean. Focus on nodes, edges, degree distribution, connected components, HERE enrichment coverage, and label distribution.

**Purpose:**

We used AI to help interpret the graph output created by the preprocessing team.

**Outcome:**

The team summarized that the preprocessed graph contains:
- 200 nodes
- 1,539 edges
- 48 node features
- 22 connected components
- 13 isolated nodes
- 88.5% HERE enrichment coverage

We also clarified that the original preprocessing label distribution is edge-level, while the revised Explore baseline derives node-level labels separately for alignment with the final training task.

---

## 6. Report Writing and Wording Revision

**Prompt used:**

> Rewrite the Baseline Modeling and Misclassification Analysis sections in LaTeX so that they describe the revised node-level baseline and node-level error analysis.

**Purpose:**

We used AI to help produce clearer report wording after the code and outputs were finalized.

**Outcome:**

The report sections were rewritten to explain:
- why the baseline changed from edge-level to node-level
- how binary and multiclass labels were derived
- why all-feature and no-HERE versions were both reported
- why macro-F1 is important under class imbalance
- how misclassification analysis supports the need for graph-aware models

The team reviewed and edited the generated text before integrating it into the final report.

---

## 7. Presentation / Oral Explanation Preparation

**Prompt used:**

> Help me explain the EDA section in simple terms for the final meeting. Include what we did, what results we found, and how this helps the later teams.

**Purpose:**

We used AI to prepare a clear oral explanation for the final project discussion.

**Outcome:**

The final explanation emphasized that EDA contributed by:
- validating data quality
- identifying missingness and outliers
- analyzing target-feature relationships
- inspecting graph structure
- providing simple non-graph baselines
- using misclassification analysis to show why complex intersections may require graph-based models

---

## 8. General Debugging and Formatting Help

**Prompt used:**

> Help debug this script/error message and suggest a simple fix.

**Purpose:**

AI was used occasionally to understand Python errors, path issues, output folder cleanup, and LaTeX formatting problems.

**Outcome:**

Examples included:
- identifying incorrect working directories
- cleaning old output folders before rerunning scripts
- fixing figure path mismatches in LaTeX
- simplifying wide tables so they fit the report format

---

## Notes on AI Use

AI tools were not used to fabricate results. All numerical results included in the report came from scripts executed on the project data. AI-generated suggestions were reviewed by team members and adjusted based on the actual output files, code, and project requirements.