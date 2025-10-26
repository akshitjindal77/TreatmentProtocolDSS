#  User Guide – Treatment Protocol DSS (Assignment 2: Forecasting & Optimization)


## 1. Setup (Windows)

### Prerequisites
- **Python 3.12.x** installed (check “Add Python to PATH” during installation)
- **Git** installed and available in PATH

### Installation
Clone the repository and set up your virtual environment:

git clone https://sc-gitlab.ufv.ca/202509cis480on1/ak04/assignment2.git
cd assignment2
py -3.12 -m venv .venv
source .venv/Scripts/activate  # Git Bash
# OR .\.venv\Scripts\Activate   # PowerShell
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt

### 2. Launching the App
Run the Streamlit application:

python -m streamlit run src/ui/app.py
After a few seconds, Streamlit will display:

Local URL: http://localhost:8501
Network URL: http://<your-ip>:8501
Click the Local URL (or copy-paste it into your browser) to open the app.

## 3. Using the App

### Interface Overview

The DSS application has three tabs:

1. **Evaluate Protocols (Tab 1):** Weighted scoring of treatment protocols.
2. **Forecast Demand (Tab 2):** Predicts future patient demand using historical data.
3. **Optimize Resources (Tab 3):** Allocates resources optimally using Linear Programming.

### Tab 1: Evaluate Protocols
This section implements the **multi-criteria decision model (MCDM)**.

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
---

### Tab 2: Forecast Demand

This tab trains a **Linear Regression** model using historical data from 1980 – 2024.

1. Load or preview the dataset `historical_demand.csv`.
2. Click **Run Forecast**.
3. Review displayed metrics:
   - R² – Goodness of fit  
   - RMSE – Prediction error
4. Examine visual outputs:
   - Historical vs. predicted trend line  
   - Test vs. predicted comparison table  
   - 3-year forecast table (2025–2027)

**Tips:**
- The “Run Forecast” button retrains the model.
- You can upload your own CSV with the same structure to test custom data.
---
### Tab 3: Optimize Resources

This tab uses **Linear Programming (PuLP)** to recommend how resources should be allocated given the forecasted demand.

1. Select a **scenario**:
   - Baseline, Optimistic, or Pessimistic.
2. Enter or confirm:
   - Annual budget, staff-hour cost, bed-day cost.
3. Click **Run Optimization**.
4. Review results:
   - Allocation table by protocol
   - Key performance indicators (KPIs): total cost, budget utilization %, staff/bed usage
   - Charts:
     - Bar chart – patients allocated per protocol  
     - Donut – budget usage  
     - Resource utilization bars

**Interpretation:**
- If “Budget binding = True,” the system used the full budget.
- You can experiment by adjusting scenario factors or costs to see how results shift.
---

## 4. Troubleshooting

| **Issue** | **Solution** |
|------------|--------------|
| `ModuleNotFoundError: yaml` | Run `pip install pyyaml` |
| Forecast model shows flat line | Check that “year” column is numeric and continuous. |
| Optimizer fails to run | Ensure PuLP is installed (`pip install pulp`) and all numeric inputs are valid. |
| No feasible solution | Relax budget, staff-hour, or bed-day constraints. |


---

## 5. Closing the App

Stop the server by pressing `Ctrl + C` in the terminal.  
Deactivate the virtual environment with:

deactivate

## 6. Running Tests

## 6. Running Tests

Run automated validation and model tests:

pytest -q

Expected output:

tests/test_mcdm.py ....       [33%]
tests/test_predict.py ....    [66%]
tests/test_optimize.py ....   [100%]

A dot `.` means the test passed.


## 7. Recommended Workflow

   1. Open **Tab 1 (Evaluate Protocols)** – Explore current protocol performance.
   2. Switch to **Tab 2 (Forecast Demand)** – Predict patient load for the next 3 years.
   3. Move to **Tab 3 (Optimize Resources)** – Allocate resources based on predicted demand.
   4. Adjust scenarios (Baseline / Optimistic / Pessimistic) for what-if analysis.
   5. Export results or screenshots for reporting.