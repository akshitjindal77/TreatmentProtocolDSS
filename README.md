# 🏥 Treatment Protocol DSS – Forecasting Demand & Optimizing Resource Allocation

## 📖 Overview
This project extends the **Decision Support System (DSS)** from Assignment 1 into a full **Predictive + Prescriptive Analytics** tool for healthcare planning.  
It supports **forecasting future patient demand** using machine learning (Linear Regression) and **optimizing resource allocation** using Linear Programming (PuLP).

It now combines:
- 🧠 **Predictive Modeling:** estimates future patient load from historical trends (1980–2024)
- ⚙️ **Prescriptive Optimization:** allocates staff, beds, and budget to minimize cost while meeting demand
- 📊 **Interactive Visualization:** charts, KPIs, and scenario simulations for “what-if” decision analysis

---

## ✨ Features
### 🧠 Tab 1 – Multi-Criteria Decision Model
- Weighted scoring of protocols (efficacy vs cost)
- Visual analysis with bar and bubble charts
- “Run Analysis” button for interactive recalculation

### 🧮 Predictive Analytics (Tab 2)
- Loads historical data (1980 – 2024)
- Trains Linear Regression model with chronological split (last 20% for testing)
- Forecasts future patients for 3 years (2025–2027)
- Displays R² and RMSE metrics with actual vs predicted plots
- Trend graphs for acuity and cost indices

### ⚖️ Prescriptive Analytics (Tab 3)
- Linear Programming optimizer (PuLP)
- Constraints: budget, staff-hours, bed-days
- Scenarios: Baseline, Optimistic, Pessimistic
- Allocation table + charts (bars, donut pie, utilization bars)
- KPIs: total cost, budget use %, staff/bed utilization, binding constraints

---

## 🗂 Project Structure
assignment2/
├─ src/
│  ├─ data/                 # CSV loaders + validators
│  ├─ models/
│  │  ├─ mcdm.py            # Weighted scoring (A1)
│  │  ├─ predict.py         # Predictive model (A2)
│  │  └─ optimize_lp.py     # Linear Programming optimizer (A2)
│  └─ ui/app.py             # Streamlit UI (Tabs 1–3)
├─ data/sample/
│  ├─ protocols.csv
│  ├─ cost_capacity.csv
│  └─ historical_demand.csv
├─ src/config/config.yaml   # central config (paths, horizons, scenarios)
├─ docs/
│  ├─ design.md
│  └─ user_guide.md
├─ tests/
│  ├─ test_predict.py
│  ├─ test_optimize.py
│  └─ test_mcdm.py
├─ requirements.txt
└─ README.md


---

## 🚀 Setup & Installation (Windows)

### 1. Clone the repository

git clone https://sc-gitlab.ufv.ca/202509cis480on1/ak04/assignment2.git
cd assignment2

### 2. Create & activate virtual environment

py -3.12 -m venv .venv
source .venv/Scripts/activate 


### 3. Install dependencies

python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
Running the App
Launch Streamlit:

python -m streamlit run src/ui/app.py
Open the Local URL shown in the terminal (e.g., http://localhost:8501) in your browser.

##  Running Tests
Run all tests to verify scoring and optimizer logic:

pytest
You should see all tests passing:

tests/test_mcdm.py ....       [50%]
tests/test_optimizer.py ....  [100%]

## Dependencies
- streamlit
- pandas, numpy, scikit-learn
- pulp (for linear programming)
- pyyaml (for config loading)
- altair (for charts)

##  Documentation
Design Document – system architecture, data, and model details

User Guide – setup, usage steps, troubleshooting

## 👤 Author
 - Student: Akshit Jindal
 - Student ID: 300206904
 - Course: CIS 480: Decision Support Systems – Fall 2025
 - Assignment: #2 – Predictive & Prescriptive Decision Support System

##  Tagging for Submission
When ready to submit:

git add .
git commit -m "Final submission for Assignment 2"
git push origin main
git tag assignment2-final
git push origin assignment2-final

## 📊 Example Outputs
- **Tab 1:** Top-10 protocol scores & Efficacy vs Cost bubble chart  
- **Tab 2:** Forecast plot (1980–2027) with metrics R² and RMSE  
- **Tab 3:** Optimal allocation table, KPI cards, resource utilization bars, budget donut chart

##  Notes
Uses sample, de-identified data — safe for local use.
Streamlit telemetry is optional (see docs/design.md for disabling).

---

