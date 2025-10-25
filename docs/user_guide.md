# 🧑‍💻 User Guide – Treatment Protocol DSS

## 1. Setup (Windows)

### Prerequisites
- **Python 3.12.x** installed (check “Add Python to PATH” during installation)
- **Git** installed and available in PATH

### Installation
Clone the repository and set up your virtual environment:

git clone <your-gitlab-repo-url>
cd assignment1
py -3.12 -m venv .venv
source .venv/Scripts/activate  # Git Bash
# OR .\.venv\Scripts\Activate   # PowerShell
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt

### 2. Launching the App
Run the Streamlit application:

streamlit run src/ui/app.py
After a few seconds, Streamlit will display:

Local URL: http://localhost:8501
Network URL: http://<your-ip>:8501
Click the Local URL (or copy-paste it into your browser) to open the app.

## 3. Using the App

### Step 1: Load Data
By default, the app loads:

- `data/sample/protocols.csv`
- `data/sample/cost_capacity.csv`

Optionally, upload your own CSVs with the same column structure to analyze real or custom scenarios.

---

### Step 2: Adjust Weights
Use sliders to set importance for:

- **Efficacy rate**
- **Adverse event rate**
- **Cost per patient**
- **Staff hours per patient**
- **Bed days per patient**
- **Availability score**
- **Evidence level**

> **Note:** Weights are automatically normalized so they always sum to 1.

---

### Step 3: Adjust Constraints
Enter:

- **Annual Budget**
- **Annual Staff-Hours Capacity**
- **Annual Bed-Days Capacity**
- **Cost per Staff Hour**
- **Cost per Bed-Day**

---

### Step 4: Run Analysis
Click **Run Analysis** to compute results.

Review outputs:

- **Top Protocols (All):** Ranked by composite score  
- **Feasible Protocols:** Protocols that meet budget & resource constraints  
- **Bar Chart:** Visual comparison of top scores  

---

### Step 5: What-If Analysis
Modify weights or constraints and re-run to see how recommendations change.

---

## 4. Troubleshooting

| **Issue** | **Solution** |
|----------|--------------|
| No protocols in feasible set | Increase budget/capacity or adjust patient counts. |
| Validation error on CSV upload | Check column names and numeric values; ensure format matches sample files. |
| Port 8501 already in use | Streamlit automatically selects a free port and displays it. Use the new URL. |

---

## 5. Closing the App

Stop the server by pressing `Ctrl + C` in the terminal.  
Deactivate the virtual environment with:

deactivate

## 6. Running Tests

Verify model logic and optimizer filtering with:

pytest

Expected output:

tests/test_mcdm.py .        [50%]
tests/test_optimizer.py .   [100%]

A dot . means the test passed.

## 7. Recommended Workflow

   - Load sample or real data.
   - Adjust weights to reflect management priorities.
   - Enter realistic budget and capacity constraints.
   - Run analysis and review top-ranked protocols.
   - Use what-if analysis to explore alternate resource scenarios.
   - Present results (including feasible set) to management for decision-making.