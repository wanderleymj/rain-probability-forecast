# Open-Meteo Data Contract (Valledupar)

Single source of truth for endpoints, coordinates, units, variables, and storage format shared between `ml-pipeline/` (training & inference) and `backend/` (live serving).

## 1. Geographic & Temporal Parameters
- **Location:** Valledupar, Cesar, Colombia (fixed reference point)
- **Requested Coordinates:** `latitude = 10.4631`, `longitude = -73.2532`
- **Snapped Grid Cell (`ecmwf_ifs`):** `10.439367, -73.28345` (`elevation = 169 m`)
- **Timezone:** `auto` on request; validate response equals `America/Bogota` (`utc_offset_seconds = -18000`)
- **Temporal Resolution:** Hourly (`hourly`)
- **Date Range:** `2022-01-01` to `2026-11-30` (1,795 days / 43,080 hourly timestamps)

## 2. Data Sources (Roles)
| Role | Endpoint | Model | Purpose |
| :--- | :--- | :--- | :--- |
| **Features (`X`)** | `https://historical-forecast-api.open-meteo.com/v1/forecast` | `ecmwf_ifs` | Archived hourly forecasts aligned with live serving API to avoid training-serving skew. |
| **Ground Truth (`y`)** | Historical Weather / Archive API *(confirm exact URL & snapped elevation)* | `ERA5` / `ERA5-Land` *(confirm param)* | Reanalysis observed precipitation used to build the 1–3h rain target labels. |
| **Live Serving** | Weather Forecast API *(Spring Boot, Milestone 3)* | `ecmwf_ifs` | Must match the feature schema, model, and units used during training. |

## 3. Explicit Units & Variable Set
Lock these unit parameters in every request (both Python and Spring Boot) and verify `hourly_units` in the saved JSON:
- `temperature_unit=celsius`
- `wind_speed_unit=kmh`
- `precipitation_unit=mm`

| Category | Variable | Expected Unit | Role |
| :--- | :--- | :--- | :--- |
| **Thermal** | `temperature_2m` | `°C` | Feature (`X`) — drives convective heating |
| **Moisture** | `relative_humidity_2m`, `dew_point_2m` | `%`, `°C` | Feature (`X`) — atmospheric saturation |
| **Pressure** | `surface_pressure`, `pressure_msl` | `hPa` | Feature (`X`) — drops before storms |
| **Clouds** | `cloud_cover`, `cloud_cover_low`, `cloud_cover_mid`, `cloud_cover_high` | `%` | Feature (`X`) — separates convective vs high clouds |
| **Wind** | `wind_speed_10m`, `wind_direction_10m`, `wind_gusts_10m` | `km/h`, `°` | Feature (`X`) — SSW vs NE flows & gusts |
| **Precipitation** | `precipitation`, `rain`, `showers` | `mm` | Feature (`X`) — baseline forecast signal |
| **Instability** | `cape` *(check null rate in raw download)* | `J/kg` | Feature (`X`) — convective energy |
| **Target Label** | `precipitation` *(from Historical Weather)* | `mm` | Ground truth (`y`) — aligned in Issue #5 |

## 4. Storage Format & Immutability
- **Raw Layer (`ml-pipeline/data/raw/`, ignored by Git):** Store the raw Open-Meteo JSON responses unmodified (preserves `latitude`, `longitude`, `elevation`, `utc_offset_seconds`, and `hourly_units` inside the same file).
  - `historical_forecast_raw.json`
  - `historical_weather_raw.json`
- **Processed Layer (`ml-pipeline/data/processed/`, Issue #5):** Cleaned, aligned, and typed dataset saved as **Parquet**.

## 5. Ingestion Validation Checks
Every download must pass automated checks before closing Issue #4:
- Response `timezone == "America/Bogota"` and `utc_offset_seconds == -18000`.
- Total hourly rows match expected count (`43,080` for `2022-01-01` to `2026-11-30`).
- Report null count and percentage per variable (flag variables with missing coverage, e.g., `cape` or `showers`).
- Compare snapped coordinates and `elevation` between `historical_forecast_raw.json` and `historical_weather_raw.json`.