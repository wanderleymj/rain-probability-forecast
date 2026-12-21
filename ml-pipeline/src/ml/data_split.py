from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from src.config import (
    PROCESSED_DATASET_FILE,
    TARGET_COLUMN,
    TRAIN_END_DATE,
    VAL_END_DATE,
)


@dataclass(frozen=True)
class DatasetSplit:
    """Chronological train, validation, and test splits with explicit feature list."""

    feature_cols: list[str]
    target_col: str
    X_train: pd.DataFrame
    y_train: pd.Series
    X_val: pd.DataFrame
    y_val: pd.Series
    X_test: pd.DataFrame
    y_test: pd.Series
    train_dates: tuple[pd.Timestamp, pd.Timestamp]
    val_dates: tuple[pd.Timestamp, pd.Timestamp]
    test_dates: tuple[pd.Timestamp, pd.Timestamp]


def get_feature_columns(df: pd.DataFrame) -> list[str]:
    """Return input feature columns, excluding timestamp and all target_* columns."""
    return [
        col
        for col in df.columns
        if col != "time" and not col.startswith("target_")
    ]


def load_and_split(
    dataset_path: Path = PROCESSED_DATASET_FILE,
    target_col: str = TARGET_COLUMN,
    train_end: str = TRAIN_END_DATE,
    val_end: str = VAL_END_DATE,
) -> DatasetSplit:
    """Load the processed Parquet dataset and perform a strict chronological split."""
    df = pd.read_parquet(dataset_path)
    df["time"] = pd.to_datetime(df["time"])
    df = df.sort_values("time").reset_index(drop=True)

    feature_cols = get_feature_columns(df)

    # Safety guard: ensure no target column ever leaks into X
    leaked = [col for col in feature_cols if col.startswith("target_")]
    if leaked:
        raise ValueError(f"Target leakage detected in feature_cols: {leaked}")

    train_cutoff = pd.Timestamp(train_end)
    val_cutoff = pd.Timestamp(val_end)

    train_df = df[df["time"] <= train_cutoff]
    val_df = df[(df["time"] > train_cutoff) & (df["time"] <= val_cutoff)]
    test_df = df[df["time"] > val_cutoff]

    if train_df.empty or val_df.empty or test_df.empty:
        raise ValueError("One or more chronological splits are empty. Check date boundaries.")

    return DatasetSplit(
        feature_cols=feature_cols,
        target_col=target_col,
        X_train=train_df[feature_cols],
        y_train=train_df[target_col].astype(int),
        X_val=val_df[feature_cols],
        y_val=val_df[target_col].astype(int),
        X_test=test_df[feature_cols],
        y_test=test_df[target_col].astype(int),
        train_dates=(train_df["time"].min(), train_df["time"].max()),
        val_dates=(val_df["time"].min(), val_df["time"].max()),
        test_dates=(test_df["time"].min(), test_df["time"].max()),
    )


def print_split_summary(split: DatasetSplit) -> None:
    """Print row counts, date ranges, and positive class rates for each split."""
    total_rows = len(split.y_train) + len(split.y_val) + len(split.y_test)
    print(f"Target column: {split.target_col}")
    print(f"Feature count: {len(split.feature_cols)}")
    print(f"Features: {split.feature_cols}\n")

    for name, y, (start, end) in [
        ("Train", split.y_train, split.train_dates),
        ("Val", split.y_val, split.val_dates),
        ("Test", split.y_test, split.test_dates),
    ]:
        pct_rows = (len(y) / total_rows) * 100
        pos_rate = y.mean() * 100
        print(
            f"{name:<5} | {len(y):>6,} rows ({pct_rows:5.1f}%) | "
            f"{start} -> {end} | rain >= 0.2mm: {pos_rate:.2f}%"
        )


if __name__ == "__main__":
    data_split = load_and_split()
    print_split_summary(data_split)