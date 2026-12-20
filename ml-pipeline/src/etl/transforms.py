import json
from pathlib import Path

import numpy as np
import pandas as pd


def load_hourly_json(path: Path) -> pd.DataFrame:
    """Load an Open-Meteo raw JSON file and return its hourly data sorted by time."""
    with path.open("r", encoding="utf-8") as f:
        payload = json.load(f)

    hourly = payload["hourly"]
    df = pd.DataFrame(hourly)
    df["time"] = pd.to_datetime(df["time"])
    df = df.sort_values("time").drop_duplicates(subset=["time"]).reset_index(drop=True)
    return df


def merge_and_clean(
    forecast_df: pd.DataFrame,
    weather_df: pd.DataFrame,
    drop_columns: list[str],
) -> pd.DataFrame:
    """Merge forecast features (X) with reanalysis precipitation (y) on timestamp."""
    existing_drops = [col for col in drop_columns if col in forecast_df.columns]
    clean_forecast = forecast_df.drop(columns=existing_drops)

    clean_weather = weather_df[["time", "precipitation"]].rename(
        columns={"precipitation": "observed_precipitation"}
    )

    merged = clean_forecast.merge(clean_weather, on="time", how="inner")
    merged = merged.sort_values("time").reset_index(drop=True)
    return merged


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Engineer meteorological and temporal features using only t and past values (no leakage)."""
    out = df.copy()

    # Dew point depression: smaller gap indicates higher saturation
    out["dew_point_spread"] = out["temperature_2m"] - out["dew_point_2m"]

    # Past-looking differences (positive shift = look back in time)
    out["pressure_diff_1h"] = out["surface_pressure"] - out["surface_pressure"].shift(1)
    out["pressure_diff_3h"] = out["surface_pressure"] - out["surface_pressure"].shift(3)
    out["humidity_diff_3h"] = out["relative_humidity_2m"] - out["relative_humidity_2m"].shift(3)
    out["temp_diff_3h"] = out["temperature_2m"] - out["temperature_2m"].shift(3)

    # Rolling 3-hour windows ending at t (never centered)
    out["forecast_precip_rolling_3h"] = out["precipitation"].rolling(window=3).sum()
    out["cloud_cover_low_rolling_3h"] = out["cloud_cover_low"].rolling(window=3).mean()

    # Cyclical wind direction components
    wind_rad = np.deg2rad(out["wind_direction_10m"])
    out["wind_u"] = -out["wind_speed_10m"] * np.sin(wind_rad)
    out["wind_v"] = -out["wind_speed_10m"] * np.cos(wind_rad)

    # Cyclical time encodings
    hour = out["time"].dt.hour
    month = out["time"].dt.month
    out["hour_sin"] = np.sin(2 * np.pi * hour / 24.0)
    out["hour_cos"] = np.cos(2 * np.pi * hour / 24.0)
    out["month_sin"] = np.sin(2 * np.pi * month / 12.0)
    out["month_cos"] = np.cos(2 * np.pi * month / 12.0)

    return out


def add_targets(
    df: pd.DataFrame,
    horizons: list[int],
    threshold_mm: float,
) -> pd.DataFrame:
    """Build future precipitation targets strictly from observed_precipitation."""
    out = df.copy()
    precip_cols: list[str] = []

    for h in horizons:
        col_name = f"target_precip_t{h}"
        out[col_name] = out["observed_precipitation"].shift(-h)
        out[f"target_rain_{h}h"] = (out[col_name] >= threshold_mm).astype("Int64")
        precip_cols.append(col_name)

    total_future_precip = out[precip_cols].sum(axis=1, min_count=len(precip_cols))
    out["target_rain_next_3h"] = (total_future_precip >= threshold_mm).astype("Int64")

    return out