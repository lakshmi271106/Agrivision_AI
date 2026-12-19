"""Leakage-conscious tabular yield modeling helpers."""

from __future__ import annotations

import csv
from io import BytesIO
from collections.abc import Callable

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.ensemble import RandomForestRegressor

MAX_CSV_BYTES = 50 * 1024 * 1024


def read_csv_bytes(data: bytes) -> pd.DataFrame:
    """Read CSV bytes and reject malformed or empty tables with a clear error."""
    if not data:
        raise ValueError("The uploaded CSV is empty.")
    if len(data) > MAX_CSV_BYTES:
        raise ValueError("CSV must be 50 MB or smaller.")
    try:
        header = next(csv.reader(data.decode("utf-8-sig").splitlines()), [])
        normalized_header = [str(column).strip() for column in header]
        if any(not column for column in normalized_header) or len(set(normalized_header)) != len(normalized_header):
            raise ValueError("Column names must be non-empty and unique.")
        frame = pd.read_csv(BytesIO(data))
    except (UnicodeDecodeError, pd.errors.ParserError, ValueError, StopIteration) as exc:
        if isinstance(exc, ValueError) and str(exc) == "Column names must be non-empty and unique.":
            raise
        raise ValueError(f"Could not read this CSV: {exc}") from exc
    if frame.empty or len(frame.columns) == 0:
        raise ValueError("The CSV has no data rows or columns.")
    frame.columns = normalized_header
    return frame


def evaluate_regressors(
    frame: pd.DataFrame,
    target: str,
    excluded_features: list[str] | None = None,
    test_size: float = 0.2,
    random_state: int = 42,
    progress_callback: Callable[[str, str], None] | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Fit baseline, linear, and forest regressors; return metrics and held-out predictions."""
    if target not in frame.columns:
        raise ValueError("Choose a target column that exists in the table.")
    if not 0.1 <= test_size <= 0.5:
        raise ValueError("Test split must be between 10% and 50%.")

    clean = frame.copy()
    y = pd.to_numeric(clean[target], errors="coerce")
    clean = clean.loc[y.notna()].copy()
    y = y.loc[y.notna()].astype(float)
    if len(clean) < 5:
        raise ValueError("At least 5 rows with numeric target values are required.")
    if not np.isfinite(y.to_numpy()).all():
        raise ValueError("Target values must be finite numbers.")

    excluded = set(excluded_features or []) | {target}
    features = [column for column in clean.columns if column not in excluded]
    if not features:
        raise ValueError("Select at least one feature column other than the target.")
    X = clean[features].replace([np.inf, -np.inf], np.nan)
    numeric = X.select_dtypes(include=["number", "bool"]).columns.tolist()
    categorical = [column for column in features if column not in numeric]
    if not numeric and not categorical:
        raise ValueError("No usable feature columns were found.")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state
    )
    numeric_linear = Pipeline(
        [("impute", SimpleImputer(strategy="median", keep_empty_features=True)), ("scale", StandardScaler())]
    )
    numeric_tree = SimpleImputer(strategy="median", keep_empty_features=True)
    categorical_pipe = Pipeline(
        [("impute", SimpleImputer(strategy="most_frequent", keep_empty_features=True)),
         ("encode", OneHotEncoder(handle_unknown="ignore"))]
    )

    def preprocess(linear: bool) -> ColumnTransformer:
        transformers = []
        if numeric:
            transformers.append(("numeric", numeric_linear if linear else numeric_tree, numeric))
        if categorical:
            transformers.append(("categorical", categorical_pipe, categorical))
        return ColumnTransformer(transformers, remainder="drop")

    estimators = [
        ("Mean baseline", DummyRegressor(strategy="mean"), False),
        ("Linear Regression", LinearRegression(), True),
        ("Random Forest", RandomForestRegressor(n_estimators=200, min_samples_leaf=1, random_state=random_state, n_jobs=-1), False),
    ]
    try:
        from xgboost import XGBRegressor
    except ImportError:
        XGBRegressor = None
    if XGBRegressor is not None:
        estimators.append(("XGBoost", XGBRegressor(n_estimators=300, max_depth=5, learning_rate=0.05, objective="reg:squarederror", random_state=random_state, n_jobs=1), False))

    rows, predictions = [], pd.DataFrame({"actual": y_test.reset_index(drop=True)})
    for name, estimator, scaled in estimators:
        if progress_callback is not None:
            progress_callback(name, "starting")
        model = Pipeline([("preprocess", preprocess(scaled)), ("model", estimator)])
        model.fit(X_train, y_train)
        predicted = model.predict(X_test)
        rows.append({
            "model": name,
            "MAE": mean_absolute_error(y_test, predicted),
            "RMSE": float(np.sqrt(mean_squared_error(y_test, predicted))),
            "R²": r2_score(y_test, predicted) if len(y_test) >= 2 else np.nan,
        })
        predictions[name] = np.asarray(predicted)
        if progress_callback is not None:
            progress_callback(name, "complete")
    metrics = pd.DataFrame(rows).sort_values("RMSE").reset_index(drop=True)
    return metrics, predictions
