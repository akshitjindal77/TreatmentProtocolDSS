# src/models/predict.py
from __future__ import annotations

from dataclasses import dataclass
from typing import List

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score



@dataclass
class ForecastResult:
    """
    Returned by train_and_forecast().
    - model_name: string label of the model
    - r2, rmse: test-set metrics (chronological split)
    - test_df: DataFrame with columns [year, y_true, y_pred]
    - forecast_df: DataFrame with columns [year, predicted_patients]
    - feature_forecast_df: DataFrame with forecasted feature columns for the future years
    """
    model_name: str
    r2: float
    rmse: float
    test_df: pd.DataFrame
    forecast_df: pd.DataFrame
    feature_forecast_df: pd.DataFrame


# ------------ helpers ------------

def _check_columns(df: pd.DataFrame, cols: List[str]) -> None:
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns in historical data: {missing}")


def _linear_trend_future(
    year: np.ndarray,
    series: np.ndarray,
    future_years: np.ndarray,
) -> np.ndarray:
    """
    Fit a simple linear trend: series ≈ a*year + b, then predict on future_years.
    """
    a, b = np.polyfit(year.astype(float), series.astype(float), 1)
    return a * future_years + b


# ------------ main API ------------

def train_and_forecast(
    hist_df: pd.DataFrame,
    target: str,
    feature_cols: List[str],
    horizon_years: int,
    random_state: int = 42,  # kept for signature compatibility
) -> ForecastResult:
    """
    Train a Linear Regression model and forecast the next `horizon_years`.

    Expected columns in hist_df:
      - 'year' (int-like ascending by calendar year, but we sort anyway)
      - target (e.g., 'patients_per_year')
      - feature_cols (must include 'year' plus ≥1 exogenous feature like 'acuity_index', 'cost_index')

    Behavior:
      - Sorts by year
      - Chronological split (last 20% = test)
      - Linear-trend extrapolation for each non-year feature into the future horizon
      - Returns tidy DataFrames for UI:
          * test_df:  [year, y_true, y_pred]
          * forecast_df: [year, predicted_patients]
          * feature_forecast_df: future values for feature_cols
    """
    # --- validation & sorting ---
    _check_columns(hist_df, list(set(feature_cols + [target, "year"])))
    df = hist_df.copy().sort_values("year").reset_index(drop=True)

    # --- chronological split (no leakage) ---
    n = len(df)
    if n < 10:
        raise ValueError("Need at least 10 rows of history for a meaningful chrono split.")
    n_test = max(1, int(round(0.2 * n)))
    n_train = n - n_test
    train = df.iloc[:n_train]
    test = df.iloc[n_train:]

    X_train = train[feature_cols].to_numpy()
    y_train = train[target].to_numpy()
    X_test = test[feature_cols].to_numpy()
    y_test = test[target].to_numpy()

    # --- model ---
    lr = LinearRegression()
    lr.fit(X_train, y_train)
    y_pred = lr.predict(X_test)

    r2 = float(r2_score(y_test, y_pred))
    rmse = float(np.sqrt(mean_squared_error(y_test, y_pred)))

    test_df = pd.DataFrame(
        {
            "year": test["year"].astype(int).values,
            "y_true": y_test,
            "y_pred": y_pred,
        }
    )

    # --- future feature frame with linear-trend extrapolation ---
    last_year = int(df["year"].max())
    future_years = np.arange(last_year + 1, last_year + 1 + int(horizon_years), dtype=int)

    feat_future = pd.DataFrame({"year": future_years})
    for col in feature_cols:
        if col == "year":
            feat_future[col] = future_years
        else:
            feat_future[col] = _linear_trend_future(
                df["year"].to_numpy(),
                df[col].to_numpy(),
                future_years.astype(float),
            )

    # --- predict future target ---
    y_future = lr.predict(feat_future[feature_cols].to_numpy())
    # safety: clamp negative predictions to 0 and round to ints for patient counts
    y_future = np.maximum(0, y_future).round(0).astype(int)

    forecast_df = pd.DataFrame(
        {
            "year": future_years.astype(int),
            "predicted_patients": y_future,
        }
    )

        # ---- Uncertainty quantification ----
    # Compute standard error of the regression
    y_train_pred = lr.predict(X_train)
    residuals = y_train - y_train_pred
    dof = len(y_train) - X_train.shape[1]  # degrees of freedom
    mse = np.sum(residuals**2) / max(dof, 1)
    se_reg = np.sqrt(mse)

    # Compute prediction interval for future points
    # z-score for 80% CI ≈ 1.28
    z = 1.28

    # Standard error of prediction for each future x
    X_future = feat_future[feature_cols].to_numpy()
    # Simplified: assume constant variance (acceptable for A3 minimum requirement)
    se_pred = np.sqrt(se_reg**2 + se_reg**2)

    lower = np.maximum(0, y_future - z * se_pred).astype(int)
    upper = np.maximum(0, y_future + z * se_pred).astype(int)

    forecast_df["lower_80"] = lower
    forecast_df["upper_80"] = upper

    return ForecastResult(
        model_name="linear_regression",
        r2=r2,
        rmse=rmse,
        test_df=test_df,
        forecast_df=forecast_df,
        feature_forecast_df=feat_future,
    )
