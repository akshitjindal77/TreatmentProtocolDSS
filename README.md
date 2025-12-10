# Treatment Protocol Decision Support System (DSS)

Interactive Streamlit app that scores treatment protocols, forecasts demand, and optimizes allocations under budget and capacity constraints. Includes uncertainty bands, scenario comparisons, and sensitivity (tornado) analysis to support evidence-based decisions.

## Features
- **Multi-criteria scoring**: Adjustable weights, rankings, feasibility filter, and visualizations.
- **Predictive analytics**: Linear regression with chronological split, forecast table, and proper OLS prediction intervals.
- **Prescriptive optimization**: LP-based allocation with budget/staff/bed constraints and KPI cards.
- **Uncertainty**: 80% prediction intervals plotted with the forecast.
- **Scenarios**: Multi-scenario optimization summary.
- **Sensitivity**: Tornado-style input perturbations to show impact.

## Project Structure
```
finalproject/
├─ src/
│  ├─ data/                # Data loaders and validation
│  ├─ models/
│  │  ├─ mcdm.py           # Multi-criteria scoring
│  │  ├─ predict.py        # Forecasting + prediction intervals
│  │  ├─ optimize_lp.py    # Linear programming optimizer
│  │  ├─ scenarios.py      # Scenario generation
│  │  └─ sensitivity.py    # Sensitivity/tornado analysis
│  └─ ui/
│     └─ app.py            # Streamlit application
├─ data/                   # Your data files (protocols, cost_capacity, historical demand)
├─ src/config/config.yaml  # Paths and default parameters
├─ docs/                   # Design and analysis docs
├─ requirements.txt
└─ README.md
```

## Getting Started (Windows)
1) **Clone**
```bash
git clone https://sc-gitlab.ufv.ca/202509cis480on1/ak04/finalproject.git
cd finalproject
```
2) **Create and activate venv**
```bash
py -3.12 -m venv .venv
.venv\Scripts\activate
```
3) **Install dependencies**
```bash
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

## Run the App
```bash
streamlit run src/ui/app.py
```
Then open the local URL (usually http://localhost:8501).

## Tests
```bash
pytest
```
## Screenshots

### Overall App Interface
<img src="docs/screens/app_overview.png" width="800">

### Protocol Scoring (MCDM)
<img src="docs/screens/mcdm.png" width="800">

### Forecasting with Prediction Intervals
<img src="docs/screens/forecast_pi.png" width="800">

### Optimization Results and KPIs
<img src="docs/screens/optimization_kpis.png" width="800">

### Scenario Analysis (Best, Baseline, Worst)
<img src="docs/screens/scenario_table.png" width="800">

### Sensitivity Analysis (Tornado Chart)
<img src="docs/screens/tornado_chart.png" width="800">

## Data and Config
- Default paths are set in `src/config/config.yaml`.
- Sample CSVs (protocols, cost_capacity, historical_demand) can be placed under `data/` or the paths in the config.
- The app supports uploading alternative CSVs from the UI (e.g., historical demand).

## Documentation
- `docs/design.md` — system architecture overview
- `docs/reflection.md` — course reflection (A3)
- `docs/uncertainty_analysis.md` — prediction intervals and impact
- `docs/user_guide.md` — optional usage walkthrough

## Dependency Versions
- streamlit 1.37.1
- pandas 2.2.2
- numpy 1.26.4
- scikit-learn 1.5.1
- scipy 1.13.1
- pulp 2.8.0
- altair 5.3.0
- pyyaml 6.0.2
- pytest 8.3.3

## Author
- Akshit Jindal
- Student ID: 300206904
- Course: CIS 480 – Decision Support Systems
- Assignment: Final Project (A1–A3 Integrated System)
