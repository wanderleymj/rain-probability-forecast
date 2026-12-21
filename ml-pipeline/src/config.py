from pathlib import Path


BASE_DIR: Path = Path(__file__).resolve().parent.parent
DATA_DIR: Path = BASE_DIR / "data"
RAW_DATA_DIR: Path = DATA_DIR / "raw"
PROCESSED_DATA_DIR: Path = DATA_DIR / "processed"


HISTORICAL_FORECAST_RAW_FILE: Path = RAW_DATA_DIR / "historical_forecast_raw.json"
HISTORICAL_WEATHER_RAW_FILE: Path = RAW_DATA_DIR / "historical_weather_raw.json"

LATITUDE: float = 10.4631
LONGITUDE: float = -73.2532
TIMEZONE: str = "auto"
EXPECTED_TIMEZONE: str = "America/Bogota"
EXPECTED_UTC_OFFSET_SECONDS: int = -18000

START_DATE: str = "2022-01-01"
END_DATE: str = "2026-11-30"


HISTORICAL_FORECAST_URL: str = "https://historical-forecast-api.open-meteo.com/v1/forecast"
HISTORICAL_WEATHER_URL: str = "https://archive-api.open-meteo.com/v1/archive"
FORECAST_MODEL: str = "ecmwf_ifs"


UNIT_PARAMS: dict[str, str] = {
    "temperature_unit": "celsius",
    "wind_speed_unit": "kmh",
    "precipitation_unit": "mm",
}


FORECAST_HOURLY_VARS: list[str] = [
    
    "temperature_2m",
    "relative_humidity_2m",
    "dew_point_2m",
    "surface_pressure",
    "cloud_cover",
    "wind_speed_10m",
    "wind_direction_10m",
    "precipitation",
    "cloud_cover_low",
    "cloud_cover_mid",
    "cloud_cover_high",
    "wind_gusts_10m",
    "showers",
    "cape",
]


PROCESSED_DATA_DIR: Path = BASE_DIR / "data" / "processed"
PROCESSED_DATASET_FILE: Path = PROCESSED_DATA_DIR / "valledupar_hourly.parquet"


DROP_FEATURE_COLUMNS: list[str] = ["showers", "cape"]


RAIN_THRESHOLD_MM: float = 0.2
TARGET_HORIZONS_HOURS: list[int] = [1, 2, 3]



MODELS_DIR: Path = BASE_DIR / "models"
MODEL_ARTIFACT_FILE: Path = MODELS_DIR / "rain_model_v1.joblib"
MODEL_METADATA_FILE: Path = MODELS_DIR / "rain_model_v1_metadata.json"

TARGET_COLUMN: str = "target_rain_next_3h"


TRAIN_END_DATE: str = "2024-12-31 23:59:59"
VAL_END_DATE: str = "2025-12-31 23:59:59"

WEATHER_HOURLY_VARS: list[str] = [
    "precipitation",
]