# Design Document – Treatment Protocol DSS

## 1. Overview
This Decision Support System (DSS) helps hospital management choose a treatment protocol over a 3–5 year planning horizon by balancing **efficacy** (patient outcomes) and **resource constraints** (budget, staff hours, bed-days).  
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

---

## 4. Data Management
### Data Sources (Multiple Datasets)
- **protocols.csv**: Contains candidate protocols and their metrics (efficacy, cost, staff hours, bed-days, availability, evidence level).
- **cost_capacity.csv**: Contains global assumptions (annual budget, staff-hour capacity, bed-day capacity, staff-hour cost, bed-day cost).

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

### Feasibility Model
Implemented in `src/models/optimizer.py`:
- Computes annual totals: cost, staff hours, bed-days.
- Filters protocols that exceed budget or capacity.
- Returns **feasible subset** still ranked by score.

---

## 6. User Interface
Built with **Streamlit** in `src/ui/app.py`:
- File uploaders for CSVs (or uses sample data).
- Sliders for criteria weights.
- Number inputs for budget, staff hours, bed-days, unit costs.
- “Run Analysis” button triggers computation.
- Results tables for:
  - Top protocols (all)
  - Feasible protocols (after constraints)
- Bar chart for top scores.

---

## 7. Architecture Diagram

data/ (CSVs)
↓
loader.py + validator.py
↓
mcdm.py (scoring) → optimizer.py (constraints)
↓
app.py (Streamlit UI)
↓
Interactive tables + charts


---

## 8. Security and Privacy
- Sample data only, no PHI/PII.
- Safe to run locally, no external data connections.
- Streamlit telemetry can be disabled by adding:
    ```toml
    [browser]
    gatherUsageStats = false
    to %userprofile%/.streamlit/config.toml.

## 9. Extensibility
 - Criteria weights easily extended with new columns.
 -  Supports uploading new datasets (scenarios).
 - Additional tests can be added for model validation.

---