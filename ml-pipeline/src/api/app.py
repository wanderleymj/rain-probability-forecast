import json
from contextlib import asynccontextmanager

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException

from src.api.schemas import HealthResponse, PredictRequest, PredictResponse
from src.config import MODEL_ARTIFACT_FILE, MODEL_METADATA_FILE
from src.etl.transforms import add_features

model_state: dict[str, object] = {}


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Load trained model artifact and metadata once on service startup."""
    if not MODEL_ARTIFACT_FILE.exists() or not MODEL_METADATA_FILE.exists():
        raise RuntimeError(
            "Model artifact or metadata not found. Run `python -m src.ml.evaluate_and_save` first."
        )

    model_state["model"] = joblib.load(MODEL_ARTIFACT_FILE)
    with MODEL_METADATA_FILE.open("r", encoding="utf-8") as f:
        model_state["metadata"] = json.load(f)

    yield
    model_state.clear()


app = FastAPI(
    title="Valledupar Rain Probability API",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    """Return service status and active model metadata summary."""
    metadata = model_state["metadata"]
    return HealthResponse(
        status="ok",
        model_version=metadata["model_version"],
        selected_model=metadata["selected_model"],
        feature_count=len(metadata["feature_cols"]),
    )


@app.post("/predict", response_model=PredictResponse)
def predict(payload: PredictRequest) -> PredictResponse:
    """Predict calibrated rain probability for the next 3 hours from a rolling window."""
    model = model_state["model"]
    metadata = model_state["metadata"]
    feature_cols: list[str] = metadata["feature_cols"]

    df = pd.DataFrame([row.model_dump() for row in payload.hourly_window])
    df["time"] = pd.to_datetime(df["time"])
    df = df.sort_values("time").drop_duplicates(subset=["time"]).reset_index(drop=True)

    if len(df) < 4:
        raise HTTPException(
            status_code=422,
            detail="At least 4 unique hourly rows are required after deduplication.",
        )

    df = add_features(df)
    latest_row = df.iloc[[-1]]

    if latest_row[feature_cols].isna().any().any():
        missing = latest_row[feature_cols].columns[latest_row[feature_cols].isna().iloc[0]].tolist()
        raise HTTPException(
            status_code=422,
            detail=f"Feature engineering produced NaN values for: {missing}",
        )

    X_live = latest_row[feature_cols]
    prob = float(model.predict_proba(X_live)[0, 1])

    return PredictResponse(
        reference_time=latest_row["time"].iloc[0].to_pydatetime(),
        rain_probability_next_3h=round(prob, 4),
        rain_threshold_mm=float(metadata["rain_threshold_mm"]),
        model_version=metadata["model_version"],
        selected_model=metadata["selected_model"],
    )