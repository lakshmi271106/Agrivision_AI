"""Reusable agriculture dataset summaries and analyses."""

from __future__ import annotations

import pandas as pd
from sklearn.cluster import KMeans
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def missing_summary(frame: pd.DataFrame) -> pd.DataFrame:
    count = frame.isna().sum()
    return pd.DataFrame({"missing": count, "missing_percent": (count / max(len(frame), 1) * 100).round(2)})


def cluster_rows(frame: pd.DataFrame, columns: list[str], clusters: int = 3) -> pd.Series:
    """Cluster selected numeric features. This is exploratory, not a validated label."""
    if len(columns) < 2:
        raise ValueError("Choose at least two numeric columns for clustering.")
    if clusters < 2 or clusters > 10:
        raise ValueError("Choose between 2 and 10 clusters.")
    values = frame[columns].apply(pd.to_numeric, errors="coerce").replace([float("inf"), float("-inf")], float("nan"))
    valid = values.notna().any(axis=1)
    if valid.sum() < clusters:
        raise ValueError("There are fewer usable rows than the requested clusters.")
    pipeline = make_pipeline(
        SimpleImputer(strategy="median", keep_empty_features=True),
        StandardScaler(),
        KMeans(n_clusters=clusters, random_state=42, n_init=10),
    )
    labels = pd.Series(pd.NA, index=frame.index, dtype="Int64", name="cluster")
    labels.loc[valid] = pipeline.fit_predict(values.loc[valid])
    return labels


def resampled_series(frame: pd.DataFrame, date_column: str, value_column: str, frequency: str = "ME") -> pd.Series:
    """Aggregate numeric observations per time period after parsing dates."""
    if date_column not in frame or value_column not in frame:
        raise ValueError("Choose valid date and numeric value columns.")
    dates = pd.to_datetime(frame[date_column], errors="coerce")
    values = pd.to_numeric(frame[value_column], errors="coerce")
    rows = pd.DataFrame({"date": dates, "value": values}).dropna()
    if rows.empty:
        raise ValueError("No rows contain both a valid date and numeric value.")
    return rows.set_index("date")["value"].resample(frequency).mean().dropna()
