import sys, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
    

import streamlit as st
import pandas as pd
from pathlib import Path

from src.data.loader import load_protocols, load_cost_capacity, cost_capacity_to_dict
from src.models.mcdm import score_protocols, DEFAULT_WEIGHTS
from src.models.optimizer import apply_constraints


st.set_page_config(page_title="Healthcare DSS - Protocol Selection", layout="wide")

st.title("Healthcare DSS: Treatment Protocol Selection (Strategic, Management Focus)")
st.caption("Balance efficacy and resources over a 3–5 year horizon with what-if analysis.")

# --- Data upload or sample load ---
colL, colR = st.columns(2)
with colL:
    st.subheader("Protocol Data")
    prot_file = st.file_uploader("Upload protocols CSV", type=["csv"], key="prot")
with colR:
    st.subheader("Cost & Capacity Data")
    cap_file = st.file_uploader("Upload cost/capacity CSV", type=["csv"], key="cap")

if prot_file:
    protocols_df = pd.read_csv(prot_file)
else:
    sample_path = Path("data/sample/protocols.csv")
    protocols_df = load_protocols(sample_path)

if cap_file:
    costcap_df = pd.read_csv(cap_file)
else:
    sample_cap = Path("data/sample/cost_capacity.csv")
    costcap_df = load_cost_capacity(sample_cap)

config = cost_capacity_to_dict(costcap_df)

st.markdown("### Preview: Protocols")
st.dataframe(protocols_df.head(10), use_container_width=True)

st.markdown("### Preview: Cost/Capacity")
st.json(config)

# --- Weights ---
st.markdown("## Criteria Weights")
w_inputs = {}
cols = st.columns(len(DEFAULT_WEIGHTS))
for i, (crit, default) in enumerate(DEFAULT_WEIGHTS.items()):
    with cols[i]:
        w_inputs[crit] = st.number_input(crit, min_value=0.0, max_value=1.0, value=float(default), step=0.01)

# --- Constraints ---
st.markdown("## Constraints & Unit Costs")
c1, c2, c3, c4, c5 = st.columns(5)
with c1:
    annual_budget = st.number_input("Annual Budget", min_value=0.0, value=float(config.get("annual_budget", 3_500_000)))
with c2:
    staff_cap = st.number_input("Staff Hours Capacity (yr)", min_value=0.0, value=float(config.get("annual_staff_hours_capacity", 55_000)))
with c3:
    beddays_cap = st.number_input("Bed Days Capacity (yr)", min_value=0.0, value=float(config.get("annual_bed_days_capacity", 5_000)))
with c4:
    staff_hour_cost = st.number_input("Staff Hour Cost", min_value=0.0, value=float(config.get("staff_hour_cost", 65)))
with c5:
    bed_day_cost = st.number_input("Bed Day Cost", min_value=0.0, value=float(config.get("bed_day_cost", 1200)))

# --- Run analysis ---
st.markdown("## Results")
if st.button("Run Analysis"):
    scored, w_norm = score_protocols(protocols_df, w_inputs)
    feasible = apply_constraints(
        scored,
        annual_budget=annual_budget,
        annual_staff_hours_capacity=staff_cap,
        annual_bed_days_capacity=beddays_cap,
        staff_hour_cost=staff_hour_cost,
        bed_day_cost=bed_day_cost
    )

    st.subheader("Normalized Weights")
    st.write(w_norm)

    st.subheader("Top Protocols (All)")
    st.dataframe(scored[[
        "protocol_id","name","condition",
        "composite_score","efficacy_rate","adverse_event_rate",
        "cost_per_patient","staff_hours_per_patient","bed_days_per_patient",
        "availability_score","evidence_level"
    ]].head(10), use_container_width=True)

    st.subheader("Feasible Protocols (after Constraints)")
    st.dataframe(feasible[[
        "protocol_id","name","condition","composite_score",
        "annual_total_cost","annual_staff_hours_total","annual_bed_days_total"
    ]].head(10), use_container_width=True)

    st.bar_chart(scored.set_index("name")["composite_score"].head(8))
    st.success("Analysis complete. Adjust weights/constraints for what-if scenarios.")
else:
    st.info("Set weights and constraints, then click **Run Analysis**.")
