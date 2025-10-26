# Design Document – Treatment Protocol DSS (Assignment 2: Predictive & Prescriptive DSS)

## 1. Overview
This extended Decision Support System (DSS) integrates predictive (machine learning–based forecasting) and prescriptive (optimization) analytics. It predicts patient demand based on historical data (1980–2024) and optimizes treatment allocation to minimize costs under resource constraints.
It supports **semi-structured decision-making**, combining quantitative data with managerial judgment through adjustable weights and constraints.

---

## 2. Why Semi-Structured
The problem is not purely mathematical — management must decide:
- How much weight to give efficacy vs. cost
- How much budget/capacity they can allocate
- Whether a slightly less effective but cheaper protocol is acceptable  

Our DSS supports this by allowing users to experiment with weights and scenarios interactively.

---

## 3. Objectives
- Recommend the most suitable protocol for long-term planning.
- Provide ranked list of alternatives with transparent scoring.
- Identify which protocols are **feasible** under budget and capacity constraints.
- Allow what-if analysis (change weights, change constraints, see updated results).
- Forecast future patient demand (predictive analytics).
- Recommend optimal allocation of patients to protocols using Linear Programming (prescriptive analytics).

---

## 4. Data Management
### Data Sources (Multiple Datasets)
- **protocols.csv**: Contains candidate protocols and their metrics (efficacy, cost, staff hours, bed-days, availability, evidence level).
- **cost_capacity.csv**: Contains global assumptions (annual budget, staff-hour capacity, bed-day capacity, staff-hour cost, bed-day cost).
- **historical_demand.csv**: Contains historical patient data with columns (year, patients_per_year, acuity_index, cost_index).


### Validation
Implemented in `src/data/validator.py`:
- Ensures required columns are present.
- Checks numeric ranges (e.g., efficacy in [0,1], evidence level 1–5).
- Raises errors early to prevent bad analysis.

---

## 5. Model Management
### Decision Model (MCDM)
Implemented in `src/models/mcdm.py`:
- **Normalization**: Min–max scaling of each criterion to [0,1].
- **Benefit vs. Cost criteria**: Cost criteria are inverted so lower values are better.
- **Weighted Sum**: Composite score = Σ (weight × normalized value).
- **Ranking**: Sort protocols descending by composite score.

### Predictive Model
Implemented in `src/models/predict.py`:
- Uses **Linear Regression** to forecast patient demand.
- Input features: year, acuity_index, cost_index.
- Chronological split (last 20% for testing).
- Metrics displayed: **R²** and **RMSE**.
- Produces a 3-year forecast (e.g., 2025–2027).


### Feasibility Model
Implemented in `src/models/optimizer.py`:
- Computes annual totals: cost, staff hours, bed-days.
- Filters protocols that exceed budget or capacity.
- Returns **feasible subset** still ranked by score.

### Prescriptive Model (Optimization)
Implemented in `src/models/optimize_lp.py`:
- Uses **Linear Programming (PuLP)** to minimize total cost while meeting constraints.
- Decision variables represent patient allocation to protocols.
- Constraints:
  - Budget ≤ total annual budget
  - Staff hours ≤ annual capacity
  - Bed-days ≤ annual capacity
  - Demand ≥ forecasted patients
- Output:
  - Optimal patient allocation per protocol
  - Total cost and resource utilization KPIs
  - Visualization: allocation bar charts, donut charts for budget, and staff/bed utilization graphs.


---

## 6. User Interface
Built with **Streamlit** in `src/ui/app.py`:
### Tabs:
1. **Evaluate Protocols (Tab 1):** Multi-criteria decision-making (MCDM) — weight sliders, feasibility tables, score charts.
2. **Forecast Demand (Tab 2):** Predictive analytics — displays training data, forecast results, and model metrics.
3. **Optimize Resources (Tab 3):** Prescriptive analytics — runs the LP optimizer and visualizes optimal allocations with KPIs.

---

## 7. Architecture Diagram

data/ (CSV files)
   ↓
src/data/loader.py → validation
   ↓
src/models/
   ├─ mcdm.py (weighted scoring)
   ├─ predict.py (forecasting model)
   └─ optimize_lp.py (optimization model)
   ↓
src/ui/app.py (Streamlit interface)
   ↓
Interactive results: tables, charts, KPIs

---

## Algorithms Summary

| Component | Technique | Output |
|------------|------------|---------|
| Scoring (MCDM) | Weighted Sum Model | Ranked protocol list |
| Forecasting | Linear Regression | Predicted patient demand |
| Optimization | Linear Programming (PuLP) | Optimal allocation plan |


## 8. Security and Privacy
- Sample data only, no PHI/PII.
- All models run locally with de-identified data. No patient-identifiable or online data used. Streamlit telemetry is disabled by default.
- Streamlit telemetry can be disabled by adding:
    ```toml
    [browser]
    gatherUsageStats = false
    to %userprofile%/.streamlit/config.toml.

## 9. Extensibility
- Predictive model can be upgraded to ARIMA or Random Forest.
- Optimization can be extended with new constraints (e.g., equipment or staff skill levels).
- Modular design allows reuse in other resource-allocation projects.
---