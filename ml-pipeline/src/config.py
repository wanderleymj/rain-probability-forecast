from pathlib import Path

# Rutas del proyecto (siempre apuntan a ml-pipeline/)
BASE_DIR: Path = Path(__file__).resolve().parent.parent
DATA_DIR: Path = BASE_DIR / "data"
RAW_DATA_DIR: Path = DATA_DIR / "raw"
PROCESSED_DATA_DIR: Path = DATA_DIR / "processed"

# Archivos crudos de salida (Issue #4)
HISTORICAL_FORECAST_RAW_FILE: Path = RAW_DATA_DIR / "historical_forecast_raw.json"
HISTORICAL_WEATHER_RAW_FILE: Path = RAW_DATA_DIR / "historical_weather_raw.json"

# Ubicación y tiempo (contrato Valledupar)
LATITUDE: float = 10.4631
LONGITUDE: float = -73.2532
TIMEZONE: str = "auto"
EXPECTED_TIMEZONE: str = "America/Bogota"
EXPECTED_UTC_OFFSET_SECONDS: int = -18000

START_DATE: str = "2022-01-01"
END_DATE: str = "2026-11-30"

# Endpoints y modelo de Open-Meteo
HISTORICAL_FORECAST_URL: str = "https://historical-forecast-api.open-meteo.com/v1/forecast"
HISTORICAL_WEATHER_URL: str = "https://archive-api.open-meteo.com/v1/archive"
FORECAST_MODEL: str = "ecmwf_ifs"

# Unidades fijas para evitar training-serving skew con Spring Boot
UNIT_PARAMS: dict[str, str] = {
    "temperature_unit": "celsius",
    "wind_speed_unit": "kmh",
    "precipitation_unit": "mm",
}

# Variables de entrada (X) desde Historical Forecast
FORECAST_HOURLY_VARS: list[str] = [
    # Núcleo
    "temperature_2m",
    "relative_humidity_2m",
    "dew_point_2m",
    "surface_pressure",
    "cloud_cover",
    "wind_speed_10m",
    "wind_direction_10m",
    "precipitation",
    # Opcionales seleccionadas
    "cloud_cover_low",
    "cloud_cover_mid",
    "cloud_cover_high",
    "wind_gusts_10m",
    "showers",
    "cape",
]

# Variable objetivo (y) desde Historical Weather (reanálisis)
WEATHER_HOURLY_VARS: list[str] = [
    "precipitation",
]