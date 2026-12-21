import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    log_loss,
    roc_auc_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from src.ml.data_split import DatasetSplit, load_and_split


def build_models(random_state: int = 42) -> dict[str, object]:
    """Instantiate baseline and candidate classifiers for v1 comparison."""
    return {
        "logistic_regression": Pipeline(
            steps=[
                ("scaler", StandardScaler()),
                (
                    "clf",
                    LogisticRegression(max_iter=1000, random_state=random_state),
                ),
            ]
        ),
        "hist_gradient_boosting": HistGradientBoostingClassifier(
            learning_rate=0.05,
            max_iter=300,
            max_leaf_nodes=31,
            min_samples_leaf=50,
            l2_regularization=1.0,
            random_state=random_state,
        ),
    }


def evaluate_probabilities(y_true: np.ndarray, y_prob: np.ndarray) -> dict[str, float]:
    """Compute probabilistic classification metrics."""
    return {
        "pr_auc": float(average_precision_score(y_true, y_prob)),
        "roc_auc": float(roc_auc_score(y_true, y_prob)),
        "brier": float(brier_score_loss(y_true, y_prob)),
        "log_loss": float(log_loss(y_true, y_prob)),
    }


def print_metrics(label: str, metrics: dict[str, float]) -> None:
    """Print a compact summary line for evaluation metrics."""
    print(
        f"  {label:<12} | PR-AUC: {metrics['pr_auc']:.4f} | "
        f"ROC-AUC: {metrics['roc_auc']:.4f} | "
        f"Brier: {metrics['brier']:.4f} | "
        f"LogLoss: {metrics['log_loss']:.4f}"
    )


def run_comparison(split: DatasetSplit) -> dict[str, dict[str, dict[str, float]]]:
    """Train all candidate models on Train and report metrics on Val and Test."""
    models = build_models()
    results: dict[str, dict[str, dict[str, float]]] = {}

    for name, model in models.items():
        print(f"\n=== Model: {name} ===")
        model.fit(split.X_train, split.y_train)

        val_prob = model.predict_proba(split.X_val)[:, 1]
        test_prob = model.predict_proba(split.X_test)[:, 1]

        val_metrics = evaluate_probabilities(split.y_val.to_numpy(), val_prob)
        test_metrics = evaluate_probabilities(split.y_test.to_numpy(), test_prob)

        print_metrics("Val (2025)", val_metrics)
        print_metrics("Test (2026)", test_metrics)

        results[name] = {"val": val_metrics, "test": test_metrics}

    return results


if __name__ == "__main__":
    dataset_split = load_and_split()
    run_comparison(dataset_split)