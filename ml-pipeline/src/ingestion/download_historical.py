import json
from pathlib import Path
from typing import Any

from src import config
from src.ingestion.open_meteo_client import fetch_open_meteo_json


def build_base_params() -> dict[str, Any]:
    return {
        "latitude": config.LATITUDE,
        "longitude": config.LONGITUDE,
        "start_date": config.START_DATE,
        "end_date": config.END_DATE,
        "timezone": config.TIMEZONE,
        **config.UNIT_PARAMS,
    }


def build_forecast_params() -> dict[str, Any]:
    return {
        **build_base_params(),
        "hourly": ",".join(config.FORECAST_HOURLY_VARS),
        "models": config.FORECAST_MODEL,
    }


def build_weather_params() -> dict[str, Any]:
    return {
        **build_base_params(),
        "hourly": ",".join(config.WEATHER_HOURLY_VARS),
    }


def validate_and_report(
    payload: dict[str, Any],
    expected_vars: list[str],
    label: str,
) -> None:
    if "hourly" not in payload:
        raise ValueError(f"[{label}] The response does not contain the key 'hourly'.")

    timezone = payload.get("timezone")
    utc_offset = payload.get("utc_offset_seconds")
    if timezone != config.EXPECTED_TIMEZONE or utc_offset != config.EXPECTED_UTC_OFFSET_SECONDS:
        raise ValueError(
            f"[{label}] Unexpected timezone: timezone={timezone}, utc_offset_seconds={utc_offset}"
        )

    hourly = payload["hourly"]
    times = hourly.get("time", [])
    total_rows = len(times)

    print(f"\n=== {label} ===")
    print(f"Adjusted cell: ({payload.get('latitude')}, {payload.get('longitude')}) | Elevation: {payload.get('elevation')} m")
    print(f"Time zone: {timezone} (offset {utc_offset}s)")
    print(f"Time slots: {total_rows} ({times[0] if times else 'N/A'} -> {times[-1] if times else 'N/A'})")
    print("Units:", payload.get("hourly_units"))
    print("Nulls by variable:")

    for var in expected_vars:
        if var not in hourly:
            print(f"  - {var}: INCOMPLETE RESPONSE (missing variable)")
            continue
        values = hourly[var]
        null_count = sum(1 for v in values if v is None)
        pct = (null_count / total_rows * 100) if total_rows else 0.0
        print(f"  - {var}: {null_count} / {total_rows} ({pct:.2f}%)")


def save_raw_json(payload: dict[str, Any], output_path: Path) -> None:
    """Save the raw JSON response without modifying it."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False)
    print(f"Saved to: {output_path}")


def main() -> None:
    print("Downloading Historical Forecast (features X)...")
    forecast_payload = fetch_open_meteo_json(
        url=config.HISTORICAL_FORECAST_URL,
        params=build_forecast_params(),
    )
    validate_and_report(forecast_payload, config.FORECAST_HOURLY_VARS, "Historical Forecast")
    save_raw_json(forecast_payload, config.HISTORICAL_FORECAST_RAW_FILE)

    print("\nDownloading Historical Weather (ground truth y)...")
    weather_payload = fetch_open_meteo_json(
        url=config.HISTORICAL_WEATHER_URL,
        params=build_weather_params(),
    )
    validate_and_report(weather_payload, config.WEATHER_HOURLY_VARS, "Historical Weather")
    save_raw_json(weather_payload, config.HISTORICAL_WEATHER_RAW_FILE)


if __name__ == "__main__":
    main()