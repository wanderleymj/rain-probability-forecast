import json

import joblib
import numpy as np
from sklearn.calibration import CalibratedClassifierCV
from sklearn.inspection import permutation_importance

from src.config import (
    MODEL_ARTIFACT_FILE,
    MODEL_METADATA_FILE,
    MODELS_DIR,
    RAIN_THRESHOLD_MM,
)
from src.ml.data_split import load_and_split
from src.ml.train import build_models, evaluate_probabilities, print_metrics


def print_reliability_bins(y_true: np.ndarray, y_prob: np.ndarray, n_bins: int = 5) -> None:
    """Print average predicted probability vs observed rain frequency per bin."""
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    print("  Bin         | Count  | Avg Pred | Actual Rain")
    for i in range(n_bins):
        lo, hi = edges[i], edges[i + 1]
        if i == n_bins - 1:
            mask = (y_prob >= lo) & (y_prob <= hi)
        else:
            mask = (y_prob >= lo) & (y_prob < hi)
        count = int(mask.sum())
        if count == 0:
            print(f"  [{lo:.1f}, {hi:.1f}] | {count:>6} |      N/A |         N/A")
        else:
            print(
                f"  [{lo:.1f}, {hi:.1f}] | {count:>6} | "
                f"{y_prob[mask].mean() * 100:7.2f}% | {y_true[mask].mean() * 100:10.2f}%"
            )


def fit_calibrated(base_model, X_val, y_val, method: str):
    """Wrap an already-fitted model with post-hoc probability calibration."""
    try:
        from sklearn.frozen import FrozenEstimator

        calibrator = CalibratedClassifierCV(FrozenEstimator(base_model), method=method)
    except ImportError:
        calibrator = CalibratedClassifierCV(base_model, method=method, cv="prefit")

    calibrator.fit(X_val, y_val)
    return calibrator


def main() -> None:
    split = load_and_split()
    base_model = build_models()["hist_gradient_boosting"]
    base_model.fit(split.X_train, split.y_train)

    candidates = {
        "raw_hgb": base_model,
        "calibrated_sigmoid": fit_calibrated(base_model, split.X_val, split.y_val, "sigmoid"),
        "calibrated_isotonic": fit_calibrated(base_model, split.X_val, split.y_val, "isotonic"),
    }

    y_val_np = split.y_val.to_numpy()
    y_test_np = split.y_test.to_numpy()
    all_metrics: dict[str, dict[str, dict[str, float]]] = {}

    for name, model in candidates.items():
        print(f"\n=== Candidate: {name} ===")
        val_prob = model.predict_proba(split.X_val)[:, 1]
        test_prob = model.predict_proba(split.X_test)[:, 1]

        val_m = evaluate_probabilities(y_val_np, val_prob)
        test_m = evaluate_probabilities(y_test_np, test_prob)
        print_metrics("Val (2025)", val_m)
        print_metrics("Test (2026)", test_m)
        print("  Reliability on Test (2026):")
        print_reliability_bins(y_test_np, test_prob, n_bins=5)

        all_metrics[name] = {"val": val_m, "test": test_m}

    winner_name = "calibrated_sigmoid"
    winner_model = candidates[winner_name]
    print(f"\n>>> Selected model: {winner_name}")

    # Permutation importance on raw base model using Val (2025)
    print("\n=== Top 10 Feature Importances (Permutation on Val, Brier loss) ===")
    perm = permutation_importance(
        base_model,
        split.X_val,
        split.y_val,
        scoring="neg_brier_score",
        n_repeats=5,
        random_state=42,
        n_jobs=-1,
    )
    ranked = sorted(
        zip(split.feature_cols, perm.importances_mean),
        key=lambda x: x[1],
        reverse=True,
    )
    for feat, score in ranked[:10]:
        print(f"  {feat:<28} {score:.5f}")

    # Save artifact and metadata
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(winner_model, MODEL_ARTIFACT_FILE)

    metadata = {
        "model_version": "v1",
        "selected_model": winner_name,
        "base_estimator": "HistGradientBoostingClassifier",
        "target_column": split.target_col,
        "rain_threshold_mm": RAIN_THRESHOLD_MM,
        "feature_cols": split.feature_cols,
        "date_ranges": {
            "train": [str(split.train_dates[0]), str(split.train_dates[1])],
            "val": [str(split.val_dates[0]), str(split.val_dates[1])],
            "test": [str(split.test_dates[0]), str(split.test_dates[1])],
        },
        "metrics": all_metrics[winner_name],
        "top_10_features": [
            {"feature": feat, "importance": round(float(score), 6)}
            for feat, score in ranked[:10]
        ],
    }
    with MODEL_METADATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    print(f"\nSaved model artifact: {MODEL_ARTIFACT_FILE}")
    print(f"Saved model metadata: {MODEL_METADATA_FILE}")


if __name__ == "__main__":
    main()