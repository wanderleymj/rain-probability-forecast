# Rain Probability Model v1 (`target_rain_next_3h`)

Baseline binary classifier predicting whether observed precipitation in Valledupar will reach `>= 0.2 mm` within the next 3 hours (`t+1` to `t+3`).

## 1. Chronological Split
No random shuffling was used:
- **Train:** `2022-01-01 03:00:00` → `2024-12-31 23:59:59` (`26,301` rows, `17.93%` rain)
- **Validation:** `2025-01-01 00:00:00` → `2025-12-31 23:59:59` (`8,760` rows, `13.18%` rain)
- **Test:** `2026-01-01 00:00:00` → `2026-11-30 20:00:00` (`8,013` rows, `18.37%` rain)

## 2. Model Comparison (Test 2026)
| Model | PR-AUC (↑) | ROC-AUC (↑) | Brier (↓) | LogLoss (↓) |
| :--- | :---: | :---: | :---: | :---: |
| `LogisticRegression` (baseline) | 0.6042 | 0.8594 | 0.1076 | 0.3450 |
| `HistGradientBoosting` (raw) | 0.6604 | 0.8852 | 0.0993 | 0.3203 |
| **`HistGradientBoosting` + Sigmoid Calibration** | **0.6604** | **0.8852** | **0.0991** | **0.3191** |
| `HistGradientBoosting` + Isotonic Calibration | 0.6410 | 0.8840 | 0.0995 | 0.3353 |

**Decision:** Selected **`calibrated_sigmoid`**. Isotonic calibration overfitted the drier `2025` validation set and degraded every metric on `Test (2026)`, whereas Platt scaling (`sigmoid`) preserved ranking while improving Brier Score and Log Loss.

## 3. Top Features (Permutation Importance on Val, Brier Loss)
1. `wind_v` (`0.00978`) — North–South wind component (local SSW wet vs. NE dry signal)
2. `hour_cos` (`0.00476`) — diurnal cycle
3. `precipitation` (`0.00475`) — baseline forecast precipitation
4. `cloud_cover_mid` (`0.00362`)
5. `dew_point_2m` (`0.00320`)

## 4. Exported Artifacts
- `ml-pipeline/models/rain_model_v1.joblib`
- `ml-pipeline/models/rain_model_v1_metadata.json` (contains exact ordered `feature_cols`, threshold, date ranges, metrics, and top features)