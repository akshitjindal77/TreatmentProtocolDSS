# Design Document - Treatment Protocol DSS

## 1. Overview

This Decision Support System (DSS) integrates four analytical pillars:
- **Multi-Criteria Scoring (A1):** Ranks treatment protocols using a weighted sum model.
- **Predictive Analytics (A2):** Forecasts future patient demand using linear regression and proper OLS prediction intervals.
- **Prescriptive Optimization (A2):** Allocates patients to protocols under cost, staff, and bed constraints using Linear Programming (LP).
- **Uncertainty, Scenario, and Sensitivity Analysis (A3):** Adds robustness via prediction intervals, multi-scenario optimization, and tornado-style sensitivity assessment.

The final system supports semi-structured decision-making, combining quantitative modeling with managerial judgment.

## 2. Why Semi-Structured

This planning problem cannot be fully automated because decision-makers must:
- Adjust weights for efficacy, cost, evidence, and availability.
- Determine acceptable risk under budget and capacity limits.
- Interpret model confidence based on prediction uncertainty.
- Evaluate alternative futures through scenarios.
- Understand which parameters most influence total cost.

The DSS supports experimentation with model settings and resource assumptions, enabling informed managerial decisions.

## 3. Objectives

The integrated system aims to:
- Rank protocols transparently using multi-criteria scoring.
- Identify feasible protocols under annual constraints.
- Forecast patient demand and quantify uncertainty.
- Optimize patient allocation using LP.
- Provide decision-makers with prediction intervals, scenario comparison results, and sensitivity/tornado analysis.
- Create a coherent workflow from data → prediction → optimization → robustness analysis.

## 4. Data Management

**Data Sources**
- `protocols.csv`: Protocol attributes (efficacy, cost, staff hours, bed days, evidence level, availability).
- `cost_capacity.csv`: Global constraints and unit costs (annual budget, staff-hour capacity, bed-day capacity, staff-hour cost, bed-day cost).
- `historical_demand.csv`: Time series (year, patients_per_year, acuity_index, cost_index).

**Validation** (implemented in `src/data/validator.py`)
- Ensures required columns exist.
- Checks numeric types and ranges.
- Prevents invalid protocols from entering the scoring or optimization pipeline.

## 5. Model Management

### 5.1 Multi-Criteria Decision Model
Implemented in `src/models/mcdm.py`:
- Normalization: min-max scaling.
- Benefit vs. cost treatment: cost-related criteria inverted.
- Weighted sum: composite score for ranking.
- Feasibility checks: filters protocols exceeding budget or capacity limits.
- Outputs: ranked lists and charts.

### 5.2 Predictive Model with Uncertainty
Implemented in `src/models/predict.py`:
- Uses Linear Regression on `year`, `acuity_index`, `cost_index`.
- Chronological train/test split (20% test).
- Metrics: Rı, RMSE.
- 3-year ahead forecasting.
- Proper OLS prediction intervals using design matrix, residual variance, inverse(X'X).
- Outputs: forecast table, lower/upper prediction bands, line chart with confidence region.
- Feeds directly into the optimization module.

### 5.3 Prescriptive Model (Linear Programming)
Implemented in `src/models/optimize_lp.py`:
- Objective: minimize total system cost.
- Decision variables: patients allocated to each protocol.
- Constraints:
  - Budget limit
  - Staff-hour capacity
  - Bed-day capacity
  - Must meet forecasted demand
- Outputs:
  - Allocation table
  - Total cost
  - Utilization levels for budget, staff hours, bed days
  - Identification of binding constraints
- Visualizations: allocation bar chart, budget donut, staff/bed utilization bars.

### 5.4 Scenario Analysis (A3)
Implemented in `src/models/scenarios.py`:
- Generates multiple demand scenarios such as:
  - best-case
  - mid-low
  - baseline
  - mid-high
  - worst-case
- Runs optimization for each scenario.
- Produces a comparison table and cost chart.
- Highlights how performance changes as demand fluctuates.

Scenario analysis provides insight into future uncertainty and stress-test conditions.

### 5.5 Sensitivity and Tornado Analysis
Implemented in `src/models/sensitivity.py`:
- Varies key parameters by ±10%:
  - annual budget
  - staff-hour capacity
  - bed-day capacity
  - staff-hour cost
  - bed-day cost
  - forecasted demand
- Runs optimization for each perturbed input.
- Computes change in total cost relative to baseline.
- Outputs: sensitivity results table and tornado chart ordered by impact size.

This identifies which inputs most strongly influence system performance.

## 6. User Interface

Built in Streamlit (`src/ui/app.py`).

**Tabs Overview**
- Protocol Scoring: weighted scoring, feasibility filtering, comparative charts.
- Forecasting: linear regression output, metrics, forecasts, prediction intervals.
- Optimization: LP allocation results, KPI cards, resource visualization.
- Uncertainty: prediction interval tables and confidence-band charts.
- Scenario Analysis: multi-scenario comparison tables and cost graph.
- Sensitivity Analysis: tornado chart and sensitivity table.

The UI guides the user through the entire decision-making pipeline.

## 7. Architecture Diagram

```
data/ (CSV files)
   ↓
src/data/loader.py → validation
   ↓
src/models/
   ├─ mcdm.py          # scoring
   ├─ predict.py       # forecasting + PI
   ├─ optimize_lp.py   # LP allocation
   ├─ scenarios.py     # scenario engine
   └─ sensitivity.py   # sensitivity + tornado
   ↓
src/ui/app.py          # Streamlit UI
   ↓
Interactive Outputs: tables, KPIs, forecasts, uncertainty, scenarios, tornado charts
```

## 8. Algorithms Summary

| Component    | Technique                         | Output                               |
|--------------|-----------------------------------|--------------------------------------|
| Scoring      | Weighted Sum Model                | Ranked protocols                     |
| Forecasting  | Linear Regression + OLS PI        | Forecasts & uncertainty bands        |
| Optimization | Linear Programming (PuLP)         | Optimal patient allocation           |
| Scenarios    | Multi-scenario optimization       | Comparative cost analysis            |
| Sensitivity  | Parameter perturbation            | Tornado chart                        |

## 9. Security and Privacy

- System uses sample, de-identified data only.
- No patient-identifiable information is processed.
- Runs entirely offline; no external APIs.
- Streamlit telemetry can be disabled via:
  - `%userprofile%/.streamlit/config.toml`
  - `[browser]`
  - `gatherUsageStats = false`

## 10. Extensibility

The modular architecture enables future enhancements:
- Replace linear regression with ARIMA, Prophet, or Random Forest.
- Add equipment or workforce skill constraints to LP.
- Introduce multi-objective optimization.
- Add Monte Carlo simulation for deeper uncertainty modeling.
- Replace tornado sensitivity with full global sensitivity analysis.

## 11. Conclusion

The integrated DSS now provides a complete analytical workflow: scoring → forecasting → optimization → robustness testing. It supports evidence-based decision-making and enables healthcare planners to evaluate not only what the optimal plan is, but how uncertain inputs or changes to assumptions may influence those recommendations.
