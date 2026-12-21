from src.config import (
    DROP_FEATURE_COLUMNS,
    PROCESSED_DATA_DIR,
    PROCESSED_DATASET_FILE,
    RAIN_THRESHOLD_MM,
    RAW_DATA_DIR,
    TARGET_HORIZONS_HOURS,
)
from src.etl.transforms import (
    add_features,
    add_targets,
    load_hourly_json,
    merge_and_clean,
)


def print_threshold_report(df, horizons: list[int], thresholds: list[float]) -> None:
    """Print positive class rates for different rain thresholds."""
    print("\n=== Rain Threshold Comparison ===")
    precip_cols = [f"target_precip_t{h}" for h in horizons]
    valid = df.dropna(subset=precip_cols)
    total_future = valid[precip_cols].sum(axis=1)

    for th in thresholds:
        next_3h_rate = (total_future >= th).mean() * 100
        per_h = " | ".join(
            f"+{h}h: {(valid[f'target_precip_t{h}'] >= th).mean() * 100:.2f}%"
            for h in horizons
        )
        print(f"Threshold >= {th:.1f} mm -> next_3h: {next_3h_rate:.2f}% ({per_h})")


def main() -> None:
    forecast_path = RAW_DATA_DIR / "historical_forecast_raw.json"
    weather_path = RAW_DATA_DIR / "historical_weather_raw.json"

    print("1. Loading raw JSON files...")
    forecast_df = load_hourly_json(forecast_path)
    weather_df = load_hourly_json(weather_path)

    print("2. Merging by timestamp and cleaning columns...")
    merged = merge_and_clean(forecast_df, weather_df, DROP_FEATURE_COLUMNS)
    print(f"   Rows after inner join: {len(merged):,} | Columns: {len(merged.columns)}")

    print("3. Engineering leak-free features and building targets...")
    featured = add_features(merged)
    dataset = add_targets(featured, TARGET_HORIZONS_HOURS, RAIN_THRESHOLD_MM)

    print_threshold_report(dataset, TARGET_HORIZONS_HOURS, thresholds=[0.1, 0.2, 0.5])

    # Drop edge rows (first 3 from lookback lags/rolling, last 3 from future targets)
    # and remove observed_precipitation so it can never leak into X
    dataset = dataset.drop(columns=["observed_precipitation"])
    before_drop = len(dataset)
    dataset = dataset.dropna().reset_index(drop=True)
    dropped = before_drop - len(dataset)

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    dataset.to_parquet(PROCESSED_DATASET_FILE, index=False)

    print("\n=== Exported Dataset Summary ===")
    print(f"Output file: {PROCESSED_DATASET_FILE}")
    print(f"Dropped edge/null rows: {dropped:,}")
    print(f"Final rows: {len(dataset):,} | Final columns: {len(dataset.columns)}")
    print(f"Date range: {dataset['time'].min()} -> {dataset['time'].max()}")
    print(f"Total nulls: {int(dataset.isna().sum().sum())}")
    print(f"Duplicate timestamps: {int(dataset['time'].duplicated().sum())}")


if __name__ == "__main__":
    main()