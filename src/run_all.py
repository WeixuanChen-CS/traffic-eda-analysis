from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent

from here_eda import main as run_here_eda
from here_targets import main as run_here_targets
from tomtom_eda import main as run_tomtom_eda
from tomtom_targets import main as run_tomtom_targets
from preprocessed_eda import main as run_preprocessed_eda
from preprocessed_baseline import main as run_preprocessed_baseline
from preprocessed_misclassification import main as run_preprocessed_misclassification


def main() -> None:
    run_preprocessed_eda()
    run_preprocessed_baseline()
    run_preprocessed_misclassification()
    run_here_eda()
    run_here_targets()
    run_tomtom_eda()
    run_tomtom_targets()

if __name__ == "__main__":
    main()