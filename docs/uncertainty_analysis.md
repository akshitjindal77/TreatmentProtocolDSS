# Uncertainty Analysis - Treatment Protocol DSS

## 1. Introduction

Uncertainty is an essential consideration in any decision support system, especially in healthcare settings where small changes in patient volumes or resource availability can significantly affect operational and financial outcomes. The Treatment Protocol DSS incorporates uncertainty explicitly through prediction intervals, scenario variation, and sensitivity testing. This document describes how uncertainty was quantified, how it affects the DSS outputs, and how decision-makers should interpret the results.

## 2. Why Uncertainty Matters in This DSS

The DSS uses forecasts of future patient demand to allocate resources and estimate total system cost. Demand forecasting is inherently uncertain because:
- Historical patterns may not fully reflect future changes.
- Acuity and cost indices may shift due to external factors.
- Regression models cannot capture all sources of variability.

If the DSS ignores uncertainty, it may produce recommendations that appear optimal under a single forecast but fail under slightly different conditions. Therefore, the system integrates uncertainty at multiple stages to help users understand confidence, risk, and robustness.

## 3. Prediction Interval Methodology

### 3.1 Forecast Model
The system uses Ordinary Least Squares (OLS) Linear Regression to predict patient demand using:
- Year
- Acuity Index
- Cost Index

The model is trained chronologically with the last 20% reserved for testing.

### 3.2 Why a Simple ± Error Band Is Not Enough
Early prototypes used a naive approach based on standard deviation alone. This produces constant-width bands that fail to reflect:
- Varying uncertainty depending on the position of the input in the design space
- Model confidence in areas with dense vs. sparse data
- The influence of multicollinearity and predictor scaling

A proper OLS prediction interval accounts for all of these factors.

### 3.3 Proper OLS Prediction Interval

The implemented prediction interval uses:
- The design matrix `X` for the regression model
- The residual standard error (σ)
- The variance of the prediction point `x0`
- The inverse of `(X^T X)`

The variance of the predicted mean is:
$$
\operatorname{Var}(\hat{y}_0) = \sigma^2\, x_0^{T} (X^{T} X)^{-1} x_0
$$

The variance of the prediction interval is:
$$
\operatorname{Var}_{PI} = \sigma^2 + \sigma^2\, x_0^{T} (X^{T} X)^{-1} x_0
$$

The prediction interval is then:
$$
\hat{y}_0 \pm t_{\alpha/2,\;n-p}\,\sqrt{\operatorname{Var}_{PI}}
$$

Where:
- $\hat{y}_0$ = predicted demand
- $t_{\alpha/2,\;n-p}$ = t-value for degrees of freedom
- $n$ = number of observations
- $p$ = number of predictors

The DSS uses an 80% interval, balancing interpretability with practical decision-making.

### 3.4 Interpretation

The prediction interval shows the range of demand the system is 80% confident will occur, assuming the regression model continues to hold.

Example:
| Year | Forecast | Lower (80%) | Upper (80%) |
|------|----------|-------------|-------------|
| 2025 | 317.5    | 313.7       | 321.4       |
| 2026 | 324.1    | 320.2       | 327.9       |
| 2027 | 330.7    | 326.8       | 334.6       |

Although the intervals are narrow, they are statistically correct given:
- Predictors explain most variation
- Residuals are small
- Forecasts remain close to the historical range

## 4. How Uncertainty Affects Optimization

The optimization module uses the point forecast from the regression model. However, the prediction interval represents a range of plausible demand values, meaning:
- Actual demand may be lower than the forecast
- Actual demand may exceed capacity under high-demand realizations

If actual demand is closer to the lower bound:
- Allocations may be larger than necessary
- Resources may be underutilized
- Budget impact may be lower

If demand is closer to the upper bound:
- Optimal allocations may fall short
- Staff or bed capacity could be exceeded
- Total cost may increase significantly
- Additional protocols or capacity might be required

Because of this, the DSS includes scenario analysis as a natural extension of prediction uncertainty.

## 5. Scenarios as an Extension of Uncertainty

Scenarios simulate alternative demand paths that might occur within or beyond the prediction interval:
- Best-case ≈ lower bound
- Baseline = point forecast
- Worst-case ≈ upper bound
- Mid-high and mid-low provide intermediate stress tests

For each scenario, the DSS runs the optimizer again, allowing users to explore:
- Total cost changes
- Allocation shifts
- Capacity utilization differences
- Whether constraints become binding

This helps planners prepare for a range of possible futures, rather than rely on a single deterministic forecast.

## 6. Sensitivity Analysis and Uncertainty

Prediction intervals capture uncertainty in future demand. Sensitivity analysis captures uncertainty in system parameters, such as:
- Budget
- Staff-hour limits
- Bed-day limits
- Unit costs
- Demand (direct variation)

Each parameter is varied ±10%, and the optimizer is run again. The resulting tornado chart shows which assumptions have the strongest influence on outcomes.

Typically:
- Staff-hour and bed-day unit costs have large impacts
- Capacity constraints matter when demand is high
- Budget often has a smaller marginal effect unless binding

Sensitivity analysis complements prediction intervals by explaining why outcomes may change.

## 7. Decision Implications

Prediction intervals, scenarios, and sensitivity analysis together help answer key managerial questions:
1. How confident are we in the demand forecast? Narrow intervals → strong statistical confidence.
2. What if demand is higher or lower than expected? Scenario analysis reveals cost and capacity implications.
3. Which parameters most affect total cost? The tornado chart identifies dominant drivers.
4. Are recommendations robust? If allocations remain stable across scenarios and parameter shifts, the decision is robust.

## 8. Limitations

Although rigorous, uncertainty analysis has limitations:
- Linear Regression may not capture nonlinear patterns
- Historical data may not reflect external shocks
- Interval width is sensitive to model assumptions
- Sensitivity analysis varies only one parameter at a time (local sensitivity)

Future versions could include:
- Monte Carlo simulation
- Bootstrapped regression intervals
- Global sensitivity analysis
- Nonlinear or multi-model ensembles

## 9. Conclusion

Uncertainty is a critical part of the final DSS design. By incorporating prediction intervals, scenario analysis, and sensitivity testing, the system provides:
- Transparent confidence estimates
- Robustness checks
- Clear visual aids for interpreting risk

This ensures that healthcare planners can make informed, evidence-based decisions even when future conditions are uncertain.
