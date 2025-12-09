# User Guide - Treatment Protocol DSS (Assignment 2: Forecasting & Optimization)

## 1. Setup (Windows)

### Prerequisites
- **Python 3.12.x** installed (check "Add Python to PATH" during installation)
- **Git** installed and available in PATH

### Installation
Clone the repository and set up your virtual environment:

```bash
git clone https://sc-gitlab.ufv.ca/202509cis480on1/ak04/assignment2.git
cd assignment2
py -3.12 -m venv .venv
source .venv/Scripts/activate  # Git Bash
# OR .\.venv\Scripts\Activate   # PowerShell
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

### 2. Launching the App
Run the Streamlit application:

```bash
python -m streamlit run src/ui/app.py
```

After a few seconds, Streamlit will display:
- Local URL: http://localhost:8501
- Network URL: http://<your-ip>:8501

Click the Local URL (or copy-paste it into your browser) to open the app.

## 3. Using the App

### Interface Overview
The DSS application has three tabs:
1. **Evaluate Protocols (Tab 1):** Weighted scoring of treatment protocols.
2. **Forecast Demand (Tab 2):** Predicts future patient demand using historical data.
3. **Optimize Resources (Tab 3):** Allocates resources optimally using Linear Programming.

### Tab 1: Evaluate Protocols
Implements the **multi-criteria decision model (MCDM)**.
1. Load the default datasets:
   - `protocols.csv`
   - `cost_capacity.csv`
2. Adjust weights using sliders.
3. Modify budget and capacity constraints.
4. Click **Run Analysis** to generate results.

Outputs include:
- Top protocols ranked by score
- Feasible protocols within constraints
- Bar and bubble charts comparing scores

### Tab 2: Forecast Demand
Trains a **Linear Regression** model using historical data from 1980-2024.
1. Load or preview the dataset `historical_demand.csv`.
2. Click **Run Forecast**.
3. Review displayed metrics:
   - Rı - Goodness of fit
   - RMSE - Prediction error
4. Examine visual outputs:
   - Historical vs. predicted trend line
   - Test vs. predicted comparison table
   - 3-year forecast table (2025-2027)

**Tips:**
- The "Run Forecast" button retrains the model.
- You can upload your own CSV with the same structure to test custom data.

### Tab 3: Optimize Resources
Uses **Linear Programming (PuLP)** to recommend how resources should be allocated given the forecasted demand.
1. Select a **scenario**:
   - Baseline, Optimistic, or Pessimistic.
2. Enter or confirm:
   - Annual budget, staff-hour cost, bed-day cost.
3. Click **Run Optimization**.
4. Review results:
   - Allocation table by protocol
   - Key performance indicators (KPIs): total cost, budget utilization %, staff/bed usage
   - Charts:
     - Bar chart - patients allocated per protocol
     - Donut - budget usage
     - Resource utilization bars

**Interpretation:**
- If "Budget binding = True," the system used the full budget.
- You can experiment by adjusting scenario factors or costs to see how results shift.

## 4. Troubleshooting

| **Issue** | **Solution** |
|-----------|--------------|
| `ModuleNotFoundError: yaml` | Run `pip install pyyaml` |
| Forecast model shows flat line | Check that "year" column is numeric and continuous. |
| Optimizer fails to run | Ensure PuLP is installed (`pip install pulp`) and all numeric inputs are valid. |
| No feasible solution | Relax budget, staff-hour, or bed-day constraints. |

## 5. Closing the App

Stop the server by pressing `Ctrl + C` in the terminal.  
Deactivate the virtual environment with:

```bash
deactivate
```

## 6. Running Tests

Run automated validation and model tests:

```bash
pytest -q
```

Expected output:
```
tests/test_mcdm.py ....       [33%]
tests/test_predict.py ....    [66%]
tests/test_optimize.py ....   [100%]
```
A dot `.` means the test passed.

## 7. Recommended Workflow

1. Open **Tab 1 (Evaluate Protocols)** - Explore current protocol performance.
2. Switch to **Tab 2 (Forecast Demand)** - Predict patient load for the next 3 years.
3. Move to **Tab 3 (Optimize Resources)** - Allocate resources based on predicted demand.
4. Adjust scenarios (Baseline / Optimistic / Pessimistic) for what-if analysis.
5. Export results or screenshots for reporting.

## 8. API Examples

Although this project is delivered as a Streamlit app, the core logic can be exposed behind simple HTTP endpoints for integration with other systems. Below are two illustrative API specs.

### POST /api/forecast
Forecasts total patients over the next N years using the historical dataset and model configuration.

**Request**
```
POST /api/forecast
Content-Type: application/json

{
  "horizon_years": 3,
  "features": ["year", "acuity_index", "cost_index"],
  "data_source": "historical_demand.csv"
}
```

**Response**
```
{
  "model": "linear_regression",
  "metrics": { "r2": 0.96, "rmse": 85.4 },
  "forecast": [
    { "year": 2025, "predicted_patients": 3400 },
    { "year": 2026, "predicted_patients": 3560 },
    { "year": 2027, "predicted_patients": 3730 }
  ],
  "total_forecast": 10690
}
```

### POST /api/optimize
Computes a cost-minimizing allocation that meets forecasted demand subject to budget, staff, and bed constraints.

**Request**
```
POST /api/optimize
Content-Type: application/json

{
  "demand_total": 10690,
  "scenario_factor": 1.00,
  "protocols_path": "data/sample/protocols.csv",
  "cost_capacity_path": "data/sample/cost_capacity.csv"
}
```

**Response**
```
{
  "status": "Optimal",
  "allocation": [
    { "protocol_id": 1, "name": "Protocol A", "patients_allocated": 5200 },
    { "protocol_id": 2, "name": "Protocol B", "patients_allocated": 5490 }
  ],
  "kpis": {
    "objective_total_cost": 1234567.89,
    "budget_used_pct": 92.3,
    "staff_used": 27800.5,
    "beds_used": 10560.0,
    "staff_utilization_pct": 83.5,
    "bed_utilization_pct": 70.4,
    "binding": { "budget": false, "staff": true, "beds": false }
  }
}
```

## 9. Deployment Strategy

This DSS is designed to run locally for coursework, but it can be deployed in stages to support collaboration and reproducibility.

- **Local development:** pinned environment (`requirements.txt`) and Python 3.12 venv. Streamlit UI (`streamlit run src/ui/app.py`); data/config externalized via `src/config/config.yaml`.
- **Packaging & CI:** lightweight CI (e.g., GitLab CI) to create venv, install deps, run `pytest -q`, archive artifacts.
- **Cloud hosting options:**
  - Streamlit Community Cloud: one-click demo; limited concurrency/runtime.
  - Containerized deployment: Dockerfile installs requirements, exposes 8501, runs Streamlit; host on private registry and deploy to a small VM (Azure, AWS Lightsail).
  - Internal networks: deploy behind reverse proxy (nginx) with HTTPS.
- **Data & privacy:** de-identified synthetic data. For real data, mount read-only volumes, avoid uploading PHI, enforce VPN/SSO. Disable telemetry via `%userprofile%/.streamlit/config.toml`.
- **Performance & scaling:** per-user Streamlit sessions; use multiple container replicas behind a load balancer for concurrency. The LP solver (PuLP/CBC) is fast; set solver time limits for worst cases. Cache repeated computations with `st.cache_data`.
- **Model lifecycle:** refresh historical data periodically; retrain regression on schedule; log Rı/RMSE; track drift. Keep costs, capacities, scenario factors in `config.yaml` so ops teams can adjust without code changes.

## 10. Sensitivity Analysis - Scenario Comparison

| Scenario    | Demand Factor | Demand Required | Patients Allocated | Total Cost ($) | Budget Used (%) | Staff Util (%) | Bed Util (%) | Demand Met? |
|-------------|---------------|-----------------|--------------------|----------------|-----------------|----------------|--------------|-------------|
| Pessimistic | 0.85          | 9,087           | 9,087              | 1,08X,XXX      | 78.4%           | 62.1%          | 51.3%        | Yes         |
| Baseline    | 1.00          | 10,690          | 10,690             | 1,23X,XXX      | 92.3%           | 83.5%          | 70.4%        | Yes         |
| Optimistic  | 1.15          | 12,294          | 12,294             | 1,39X,XXX      | 104.8%          | 98.6%          | 84.9%        | **Maybe**   |

## 11. References

1. Streamlit Documentation. Streamlit Docs - Building interactive data applications in Python. Available at: https://docs.streamlit.io
2. PuLP Linear Programming. Coin-OR PuLP Solver Documentation. Available at: https://coin-or.github.io/pulp/
3. scikit-learn Developers (2024). Linear Regression and Model Evaluation Metrics. Available at: https://scikit-learn.org/stable/modules/linear_model.html
4. Pandas Documentation. DataFrames and CSV Handling. Available at: https://pandas.pydata.org/docs/
5. YAML Configuration Guide. PyYAML Documentation. Available at: https://pyyaml.org/wiki/PyYAMLDocumentation
6. Kathy Schwalbe (2019). Information Technology Project Management, 9th Edition. Used for project management and DSS conceptual framework.
7. University of the Fraser Valley (UFV, 2025). CIS 480 - Decision Support Systems Course Materials. Internal assignment and rubric documentation.
8. Python Software Foundation. Official Python 3.12 Documentation. Available at: https://docs.python.org/3.12/
