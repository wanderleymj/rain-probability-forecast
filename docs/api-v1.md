# Rain Probability API v1

FastAPI service that serves calibrated `target_rain_next_3h` predictions (`observed rain >= 0.2 mm` in the next 3 hours) using the exported v1 model artifact.

## 1. Run Locally
```bash
cd ml-pipeline
uvicorn src.api.app:app --reload
```
Interactive Swagger documentation is auto-generated at `http://127.0.0.1:8000/docs`.

## 2. Endpoints
- **`GET /health`**: returns service status, `model_version`, `selected_model` (`calibrated_sigmoid`), and `feature_count` (`25`).
- **`POST /predict`**: accepts a JSON object with `hourly_window` containing **at least 4 unique consecutive hourly rows** (`t-3` to `t`) of the 12 raw Open-Meteo `ecmwf_ifs` variables.
  - Internally reuses `add_features()` from `src/etl/transforms.py` to prevent training–serving skew.
  - Returns `reference_time`, `rain_probability_next_3h` (`0.0`–`1.0`), `rain_threshold_mm` (`0.2`), `model_version`, and `selected_model`.
  - Responds with `422 Unprocessable Entity` if fewer than 4 rows are provided, if duplicate timestamps reduce the window below 4 unique hours, or if feature generation produces `NaN` values.

## 3. Model Loading
The model artifact (`ml-pipeline/models/rain_model_v1.joblib`) and metadata (`ml-pipeline/models/rain_model_v1_metadata.json`) are loaded once on startup via FastAPI `lifespan`.

## 4. Tests
```bash
cd ml-pipeline
pytest
```
Smoke tests in `tests/test_api.py` cover `/health`, a valid 4-hour `/predict` payload, and `422` validation for short windows and duplicate timestamps.