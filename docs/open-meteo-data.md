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
| **Ground Truth (`y`)** | `https://archive-api.open-meteo.com/v1/archive` | Reanalysis (default) | Reanalysis observed precipitation used to build the 1–3h rain target labels. |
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
| **Pressure** | `surface_pressure` | `hPa` | Feature (`X`) — drops before storms |
| **Clouds** | `cloud_cover`, `cloud_cover_low`, `cloud_cover_mid`, `cloud_cover_high` | `%` | Feature (`X`) — separates convective vs high clouds |
| **Wind** | `wind_speed_10m`, `wind_direction_10m`, `wind_gusts_10m` | `km/h`, `°` | Feature (`X`) — SSW vs NE flows & gusts |
| **Precipitation** | `precipitation`, `showers` *(dropped in Issue #5 ETL)* | `mm` | Feature (`X`) — baseline forecast signal |
| **Instability** | `cape` *(dropped in Issue #5 ETL)* | `J/kg` | Feature (`X`) — convective energy |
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

## 6. Rain Threshold & Processed Dataset Decision (Issue #5)

After merging Open-Meteo `historical_forecast` features (`X`) with `historical_weather` reanalysis precipitation (`y`), we evaluated three candidate rain thresholds across 43,077 valid hourly windows:

| Threshold | `target_rain_next_3h` (Cumulative) | Point-in-Time (`+1h` / `+2h` / `+3h`) |
| :--- | :--- | :--- |
| `>= 0.1 mm` | 21.93% | 13.27% |
| `>= 0.2 mm` | **17.04%** | **8.38%** |
| `>= 0.5 mm` | 11.24% | 4.85% |

**Decision:** We selected **`0.2 mm`** (`RAIN_THRESHOLD_MM = 0.2`) as the baseline rain threshold because it filters out negligible reanalysis drizzle (`0.1 mm`) while preserving a practical positive-class balance (`17.04%`) for `target_rain_next_3h` without introducing the severe imbalance seen at `0.5 mm`.

### Processed Dataset Summary (`valledupar_hourly.parquet`)
- **Rows:** 43,074 (6 edge rows dropped: first 3 from lookback lags/rolling windows, last 3 from future `shift(-3)` targets)
- **Columns:** 33 (includes leak-free features and multi-horizon targets; `observed_precipitation`, `showers`, and `cape` removed)
- **Date range:** `2022-01-01 03:00:00` → `2026-11-30 20:00:00` (`America/Bogota`)
- **Nulls / Duplicates:** 0 / 0

## 7. Chronological Train / Validation / Test Split (Issue #6)

Because weather patterns in Valledupar are strongly seasonal (dry vs. wet seasons), the processed dataset (`2022-01-01` to `2026-11-30`) is split strictly in chronological order with no shuffling so validation and test metrics reflect unseen future periods:

- **Train:** `2022-01-01` → `2024-12-31` (3 full seasonal cycles, ~61%)
- **Validation:** `2025-01-01` → `2025-12-31` (1 full seasonal cycle, ~20%) — model selection & probability calibration
- **Test:** `2026-01-01` → `2026-11-30` (~11 unseen future months, ~19%) — final unbiased evaluation