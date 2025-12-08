# src/models/predict.py
from __future__ import annotations

from dataclasses import dataclass
from typing import List

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from scipy.stats import t as t_dist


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
    X_future = feat_future[feature_cols].to_numpy()
    y_future_mean = lr.predict(X_future)

    # -------- Proper OLS prediction interval (accounts for design matrix) --------
    # Build design matrices with intercept
    X_train_design = np.column_stack([np.ones(len(X_train)), X_train])
    X_future_design = np.column_stack([np.ones(len(X_future)), X_future])

    # Inverse of X'X (pseudo-inverse for stability)
    XtX_inv = np.linalg.pinv(X_train_design.T @ X_train_design)

    # Residual-based sigma^2 estimate with correct degrees of freedom
    y_train_pred = lr.predict(X_train)
    residuals = y_train - y_train_pred
    p = X_train_design.shape[1]  # parameters including intercept
    df_resid = len(y_train) - p
    sigma2 = float((residuals @ residuals) / max(df_resid, 1))

    # t critical value for 80% PI (two-tailed)
    alpha = 0.20
    t_crit = float(t_dist.ppf(1.0 - alpha / 2.0, df=max(df_resid, 1)))

    # Leverage term for each future point: h_i = x_i' (X'X)^(-1) x_i
    leverage = np.einsum("ij,jk,ik->i", X_future_design, XtX_inv, X_future_design)

    # Prediction standard error (includes noise and parameter uncertainty)
    se_pred = np.sqrt(sigma2 * (1.0 + leverage))

    lower = y_future_mean - t_crit * se_pred
    upper = y_future_mean + t_crit * se_pred

    forecast_df = pd.DataFrame(
        {
            "year": future_years.astype(int),
            "predicted_patients": np.maximum(0.0, y_future_mean).round(0).astype(int),
            "lower_80": np.maximum(0.0, lower).round(0).astype(int),
            "upper_80": np.maximum(0.0, upper).round(0).astype(int),
        }
    )


    return ForecastResult(
        model_name="linear_regression",
        r2=r2,
        rmse=rmse,
        test_df=test_df,
        forecast_df=forecast_df,
        feature_forecast_df=feat_future,
    )
