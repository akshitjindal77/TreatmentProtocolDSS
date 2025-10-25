# 🏥 Treatment Protocol DSS – Balancing Efficacy and Resources

## 📖 Overview
This project is a **Decision Support System (DSS)** that helps hospital management select the most suitable **treatment protocol** over a 3–5 year planning horizon.  
It balances **clinical efficacy** (patient outcomes) with **resource constraints** (budget, staff time, bed-days) and supports **what-if analysis** through adjustable weights and constraints.

---

## ✨ Features
- **Multiple datasets:** protocols + cost/capacity assumptions
- **Data validation:** ensures columns and numeric ranges are correct
- **MCDM model:** weighted scoring with benefit/cost normalization
- **Feasibility filtering:** applies budget, staff-hour, and bed-day constraints
- **Interactive UI:** sliders, file uploads, result tables, bar charts
- **Scenario analysis:** experiment with different priorities and constraints
- **Automated tests:** verify model scoring and constraint filtering

---

## 🗂 Project Structure
assignment1/
├─ src/
│ ├─ data/ # CSV loaders + validators
│ ├─ models/ # MCDM scoring + optimizer
│ └─ ui/ # Streamlit interface
├─ data/sample/ # Sample protocols.csv + cost_capacity.csv
├─ docs/ # design.md + user_guide.md
├─ tests/ # pytest-based model validation
├─ requirements.txt # dependencies
└─ README.md

---

## 🚀 Setup & Installation (Windows)

### 1. Clone the repository

git clone <your-gitlab-repo-url>
cd assignment1

### 2. Create & activate virtual environment

py -3.12 -m venv .venv
source .venv/Scripts/activate 


### 3. Install dependencies

python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
▶️ Running the App
Launch Streamlit:

streamlit run src/ui/app.py
Open the Local URL shown in the terminal (e.g., http://localhost:8501) in your browser.

##  Running Tests
Run all tests to verify scoring and optimizer logic:

pytest
You should see all tests passing:

tests/test_mcdm.py ....       [50%]
tests/test_optimizer.py ....  [100%]

##  Documentation
Design Document – system architecture, data, and model details

User Guide – setup, usage steps, troubleshooting

## 👤 Author
 - Student: Akshit Jindal

 - Course: CIS 480: Decision Support Systems – Fall 2025

 - Assignment: #1 – Decision Support System

##  Tagging for Submission
When ready to submit:

git add .
git commit -m "Final submission for Assignment 1"
git push origin main
git tag assignment1-final
git push origin assignment1-final
This creates a tagged snapshot for your instructor to grade.

##  Notes
Uses sample, de-identified data — safe for local use.

Streamlit telemetry is optional (see docs/design.md for disabling).

---

