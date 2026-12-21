from datetime import datetime

from pydantic import BaseModel, Field


class HourlyForecastRow(BaseModel):
    """Single hourly Open-Meteo ecmwf_ifs forecast row matching training units."""

    time: datetime
    temperature_2m: float = Field(..., description="°C")
    relative_humidity_2m: float = Field(..., ge=0.0, le=100.0, description="%")
    dew_point_2m: float = Field(..., description="°C")
    surface_pressure: float = Field(..., gt=0.0, description="hPa")
    cloud_cover: float = Field(..., ge=0.0, le=100.0, description="%")
    cloud_cover_low: float = Field(..., ge=0.0, le=100.0, description="%")
    cloud_cover_mid: float = Field(..., ge=0.0, le=100.0, description="%")
    cloud_cover_high: float = Field(..., ge=0.0, le=100.0, description="%")
    wind_speed_10m: float = Field(..., ge=0.0, description="km/h")
    wind_direction_10m: float = Field(..., ge=0.0, le=360.0, description="degrees")
    wind_gusts_10m: float = Field(..., ge=0.0, description="km/h")
    precipitation: float = Field(..., ge=0.0, description="mm")


class PredictRequest(BaseModel):
    """Rolling hourly window ending at timestamp t (minimum 4 rows: t-3 to t)."""

    hourly_window: list[HourlyForecastRow] = Field(
        ...,
        min_length=4,
        description="At least 4 consecutive hourly forecast rows ordered by time.",
    )


class PredictResponse(BaseModel):
    """Calibrated rain probability response for the next 3 hours."""

    reference_time: datetime
    rain_probability_next_3h: float = Field(..., ge=0.0, le=1.0)
    rain_threshold_mm: float
    model_version: str
    selected_model: str


class HealthResponse(BaseModel):
    """Service health and loaded model status."""

    status: str
    model_version: str
    selected_model: str
    feature_count: int