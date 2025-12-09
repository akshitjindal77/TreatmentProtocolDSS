import sys, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


import streamlit as st
import pandas as pd
from pathlib import Path
import yaml
import numpy as np
import altair as alt

# A1 modules 
from src.data.loader import load_protocols, load_cost_capacity, cost_capacity_to_dict
from src.models.mcdm import score_protocols, DEFAULT_WEIGHTS
from src.models.optimizer import apply_constraints

# A2 new modules
from src.models.predict import train_and_forecast
from src.models.optimize_lp import optimize_allocation
from src.models.scenarios import run_scenarios, scenario_summary
from src.models.sensitivity import sensitivity_analysis, tornado_transform

st.set_page_config(page_title="Treatment Protocol DSS", layout="wide")

# ---- Config ----
CONFIG_PATH = Path("src/config/config.yaml")
cfg = {}
if CONFIG_PATH.exists():
    cfg = yaml.safe_load(CONFIG_PATH.read_text())

# ---- Data loaders (A1) ----
def load_default_data():
    pth_protocols = Path(cfg.get("paths", {}).get("protocols_csv", "data/sample/protocols.csv"))
    pth_cost = Path(cfg.get("paths", {}).get("cost_capacity_csv", "data/sample/cost_capacity.csv"))
    protocols = load_protocols(pth_protocols)
    cost_df = load_cost_capacity(pth_cost)
    return protocols, cost_df

protocols_df, cost_df = load_default_data()
cost_params = cost_capacity_to_dict(cost_df)

st.title("Treatment Protocol DSS")

tabs = st.tabs([
    "Rank & Feasibility",
    "Forecast",
    "Optimize",
    "Uncertainty",
    "Scenarios",
    "Sensitivity"
])


# ------------------- Tab 1: A1 functionality -------------------
with tabs[0]:
    st.subheader("Rank & Feasibility (with run button + richer analytics)")

    # --- Weights controls ---
    st.caption("Adjust management priorities. Weights auto-normalize to sum to 1.")
    weights = DEFAULT_WEIGHTS.copy()
    cols = st.columns(4)
    keys = list(weights.keys())
    for i, k in enumerate(keys):
        with cols[i % 4]:
            weights[k] = st.slider(k, 0.0, 1.0, float(weights[k]), 0.05)

    # Show normalized weights as a small table + chart
    w_sum = sum(weights.values()) or 1.0
    w_norm = {k: v / w_sum for k, v in weights.items()}
    w_df = pd.DataFrame({"criterion": list(w_norm.keys()), "weight": list(w_norm.values())})
    w_cols = st.columns([1, 2])
    with w_cols[0]:
        st.markdown("**Normalized Weights**")
        st.dataframe(w_df.style.format({"weight": "{:.2f}"}), hide_index=True, use_container_width=True)
    with w_cols[1]:
        st.markdown("**Weights (bar)**")
        w_chart = alt.Chart(w_df).mark_bar().encode(
            x=alt.X("weight:Q", title="Weight"),
            y=alt.Y("criterion:N", sort="-x", title="Criterion"),
            tooltip=["criterion", alt.Tooltip("weight:Q", format=".2f")]
        )
        st.altair_chart(w_chart, use_container_width=True)

    # --- Run button ---
    run = st.button("Run Analysis", type="primary")

    if not run:
        st.info("Set weights (and constraints in your data file) and click **Run Analysis** to generate rankings, feasibility, and visuals.")
    else:
        # --- Rank protocols with MCDM ---
        scored_df, _ = score_protocols(protocols_df, weights)

        # Top scores table
        st.markdown("### Ranked Protocols (All)")
        st.dataframe(scored_df, use_container_width=True)

        # KPIs
        kpi_cols = st.columns(4)
        with kpi_cols[0]:
            st.metric("Protocols Evaluated", len(scored_df))
        with kpi_cols[1]:
            top_name = scored_df.iloc[0]["name"] if len(scored_df) else "—"
            st.metric("Top Protocol", str(top_name))
        with kpi_cols[2]:
            st.metric("Mean Score", f"{scored_df['composite_score'].mean():.2f}")
        with kpi_cols[3]:
            st.metric("Score Std Dev", f"{scored_df['composite_score'].std():.2f}")

        # --- Extra Visual 1: Top-10 score bars ---
        st.markdown("#### Top-10 Composite Scores")
        top10 = scored_df.head(10)[["name", "composite_score"]]
        chart_scores = alt.Chart(top10).mark_bar().encode(
            x=alt.X("composite_score:Q", title="Composite Score"),
            y=alt.Y("name:N", sort="-x", title="Protocol"),
            tooltip=[alt.Tooltip("composite_score:Q", format=".2f"), "name:N"]
        )
        st.altair_chart(chart_scores, use_container_width=True)

        # --- Extra Visual 2: Efficacy vs Cost (bubble) ---
        st.markdown("#### Efficacy vs Cost (size = adverse events)")
        scatter_df = scored_df.copy()
        if "adverse_event_rate" in scatter_df.columns:
            scatter_df["bubble_size"] = (scatter_df["adverse_event_rate"] * 300).clip(lower=30)
        else:
            scatter_df["bubble_size"] = 60
        bubble = alt.Chart(scatter_df.head(30)).mark_circle().encode(
            x=alt.X("cost_per_patient:Q", title="Cost per Patient"),
            y=alt.Y("efficacy_rate:Q", title="Efficacy Rate"),
            size=alt.Size("bubble_size:Q", legend=None),
            color=alt.Color("composite_score:Q", title="Score", scale=alt.Scale(scheme="blues")),
            tooltip=["name", "efficacy_rate", "cost_per_patient", "adverse_event_rate", alt.Tooltip("composite_score:Q", format=".2f")]
        ).interactive()
        st.altair_chart(bubble, use_container_width=True)

        # --- Feasibility using your A1 constraint filter ---
        st.markdown("### Feasible Protocols (Under Budget/Capacity)")
        feasible_df = apply_constraints(
            scored_df,
            annual_budget=cost_params["annual_budget"],
            annual_staff_hours_capacity=cost_params["annual_staff_hours_capacity"],
            annual_bed_days_capacity=cost_params["annual_bed_days_capacity"],
            staff_hour_cost=cost_params["staff_hour_cost"],
            bed_day_cost=cost_params["bed_day_cost"],
        )
        st.dataframe(feasible_df, use_container_width=True)

        # --- Extra Visual 3: Resource use (Top-5) ---
        st.markdown("#### Annual Resource Use – Top-5 by Score")
        top5 = scored_df.head(5).copy()
        if "patients_per_year" in top5.columns:
            top5["annual_staff_hours_total"] = top5["staff_hours_per_patient"] * top5["patients_per_year"]
            top5["annual_bed_days_total"] = top5["bed_days_per_patient"] * top5["patients_per_year"]
        else:
            # fallback if patients_per_year is missing (use per-patient rates as proxy)
            top5["annual_staff_hours_total"] = top5["staff_hours_per_patient"]
            top5["annual_bed_days_total"] = top5["bed_days_per_patient"]


        stack_df = top5.melt(
            id_vars=["name"],
            value_vars=["annual_staff_hours_total", "annual_bed_days_total"],
            var_name="resource", value_name="value"
        )
        stack_df["resource"] = stack_df["resource"].map({
            "annual_staff_hours_total": "Staff Hours (annual)",
            "annual_bed_days_total": "Bed Days (annual)"
        })

        stacked = alt.Chart(stack_df).mark_bar().encode(
            x=alt.X("name:N", title="Protocol", sort="-y"),
            y=alt.Y("value:Q", title="Total"),
            color=alt.Color("resource:N", title="Resource"),
            tooltip=["name", "resource", alt.Tooltip("value:Q", format=",.0f")]
        )
        st.altair_chart(stacked, use_container_width=True)

        # --- Extra Table: Normalized criteria per protocol (top-10) ---
        st.markdown("#### Normalized Criteria (Top-10) for Transparency")
        show_cols = [c for c in scored_df.columns if c.endswith("_norm")]
        if show_cols:
            norm_view = scored_df[["name"] + show_cols].head(10)
            st.dataframe(norm_view, use_container_width=True)
        else:
            st.caption("Normalization columns not exposed by the model; skip transparency table.")



# ------------------- Tab 2: Forecast (A2) -------------------
with tabs[1]:
    st.subheader("Predictive analytics – forecast demand")

    # Load historical
    hist_path = Path(cfg.get("paths", {}).get("historical_csv", "data/sample/historical_demand.csv"))
    uploaded_hist = st.file_uploader("Upload historical_demand.csv (≥30 rows: year, patients_per_year, acuity_index, cost_index)", type=["csv"])
    if uploaded_hist:
        hist_df = pd.read_csv(uploaded_hist)
    else:
        if not hist_path.exists():
            st.warning("Missing historical_demand.csv – please upload one with ≥30 rows & ≥2 features.")
            hist_df = None
        else:
            hist_df = pd.read_csv(hist_path)

    if hist_df is not None:
        st.caption("Preview of historical data")
        st.dataframe(hist_df.head(12), use_container_width=True)

        fcfg = cfg.get("forecast", {})
        features = fcfg.get("features", ["year", "acuity_index", "cost_index"])
        target = fcfg.get("target", "patients_per_year")
        horizon = int(fcfg.get("horizon_years", 3))

        if st.button("Run forecast", type="primary"):
            try:
                fr = train_and_forecast(
                    hist_df=hist_df,
                    target=target,
                    feature_cols=features,
                    horizon_years=horizon,
                    random_state=cfg.get("random_seed", 42),
                )

                st.success(f"Model: {fr.model_name} | R²={fr.r2:.3f} | RMSE={fr.rmse:.2f}")

                # === Test set diagnostics ===
                st.markdown("**Test set vs prediction (chronological last 20%)**")
                try:
                    # New-style object (has a tidy test_df with year, y_true, y_pred)
                    test_view = fr.test_df.copy()
                except AttributeError:
                    # Back-compat with old-style object (separate series)
                    import pandas as _pd
                    # If you kept year info in hist data, align by index length best-effort
                    _n = min(len(fr.y_true), len(fr.y_pred))
                    test_view = _pd.DataFrame({
                        "y_true": fr.y_true.iloc[:_n] if hasattr(fr.y_true, "iloc") else fr.y_true[:_n],
                        "y_pred": fr.y_pred.iloc[:_n] if hasattr(fr.y_pred, "iloc") else fr.y_pred[:_n],
                    })
                st.dataframe(test_view.head(10), use_container_width=True)


                # Feature trend extrapolations (so user sees the inputs we forecasted)
                st.markdown("### Exogenous feature trends (history + forecasted)")
                feat_names = [c for c in features if c != "year"]
                if feat_names:
                    feat_hist = hist_df[["year"] + feat_names].copy()
                    feat_hist["part"] = "history"
                    feat_fc = fr.feature_forecast_df[["year"] + feat_names].copy()
                    feat_fc["part"] = "forecast"
                    feat_long = pd.concat([feat_hist, feat_fc]).melt(
                        id_vars=["year", "part"], var_name="feature", value_name="value"
                    )
                    feat_chart = alt.Chart(feat_long).mark_line(point=True).encode(
                        x="year:Q",
                        y="value:Q",
                        color="part:N",
                        column="feature:N",
                        tooltip=["year", "feature", alt.Tooltip("value:Q", format=",.3f"), "part"]
                    ).resolve_scale(y="independent")
                    st.altair_chart(feat_chart, use_container_width=True)
                else:
                    st.caption("No exogenous features to chart (only 'year' used).")

                # Show forecast table (years as integers)
                st.markdown("### Forecast table")
                fc_view = fr.forecast_df.copy()
                fc_view["year"] = fc_view["year"].astype(int)
                st.dataframe(fc_view, use_container_width=True)

                # pass forecast results to other tabs
                st.session_state["forecast_result"] = fr
                st.session_state["forecast_total"] = int(fc_view["predicted_patients"].sum())
                st.info(f"Total forecasted patients over next {horizon} years: **{st.session_state['forecast_total']}** (available in Optimize tab).")

            except Exception as e:
                st.error(str(e))

# ------------------- Tab 3: Optimize (A2) -------------------
with tabs[2]:
    st.subheader("Prescriptive analytics – optimal allocation")

    # ------------- inputs -------------
    # Forecasted total from Tab 2 (if available)
    default_forecast = int(st.session_state.get("forecast_total", 0))
    base_demand = st.number_input(
        "Forecasted total patients for the planning horizon (sum of forecast)",
        min_value=0, value=default_forecast, step=10,
        help="You can override the forecasted total here if needed."
    )

    scenarios = cfg.get("prescriptive", {}).get("scenarios", {"baseline": 1.0, "pessimistic": 0.85, "optimistic": 1.15})
    scenario_name = st.selectbox("Scenario", list(scenarios.keys()), index=0)
    factor = float(scenarios[scenario_name])

    # Show key capacities from the data file to orient the user
    _cap_cols = st.columns(3)
    _cap_cols[0].metric("Annual Budget", f"{cost_params['annual_budget']:,.0f}")
    _cap_cols[1].metric("Staff-Hours Cap", f"{cost_params['annual_staff_hours_capacity']:,.0f}")
    _cap_cols[2].metric("Bed-Days Cap", f"{cost_params['annual_bed_days_capacity']:,.0f}")

    run_opt = st.button("Run Optimization", type="primary")

    if not run_opt:
        st.info("Set the forecasted total and choose a scenario, then click **Run Optimization**.")
    else:
        if base_demand <= 0:
            st.warning("Forecasted total patients is 0. Please enter a positive number or generate a forecast in the previous tab.")
        else:
            try:
                alloc_df, kpis = optimize_allocation(
                    protocols_df=protocols_df,
                    cost_params=cost_params,
                    forecast_patients=base_demand,
                    scenario_factor=factor,
                )

                st.success(f"Solver status: {kpis['solver_status']} | Demand required: {kpis['demand_required']:,} | Allocated: {kpis['patients_allocated']:,}")

                # ------------- allocation table -------------
                st.markdown("### Allocation (patients per protocol)")
                if len(alloc_df) == 0 or alloc_df["patients_allocated"].sum() == 0:
                    st.warning("No patients allocated. Either the problem is infeasible under constraints, or demand is zero.")
                st.dataframe(alloc_df.sort_values("patients_allocated", ascending=False), use_container_width=True)

                # ------------- KPI cards -------------
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Total Cost", f"{kpis['objective_total_cost']:,.0f}")
                c2.metric("Budget Used", f"{kpis['budget_used_pct']:.1f}%")
                c3.metric("Staff Utilization", f"{kpis['staff_utilization_pct']:.1f}%")
                c4.metric("Bed Utilization", f"{kpis['bed_utilization_pct']:.1f}%")

                # ------------- charts -------------
                # A) Allocation bars (top protocols only)
                st.markdown("#### Allocation chart (Top 10 protocols)")
                top_alloc = alloc_df.sort_values("patients_allocated", ascending=False).head(10)
                alloc_chart = alt.Chart(top_alloc).mark_bar().encode(
                    x=alt.X("patients_allocated:Q", title="Patients allocated"),
                    y=alt.Y("name:N", sort="-x", title="Protocol"),
                    tooltip=["name", alt.Tooltip("patients_allocated:Q", format=",")]
                )
                st.altair_chart(alloc_chart, use_container_width=True)

                # B) Resource utilization (gauge-style bars via normalized stacked chart)
                st.markdown("#### Resource utilization vs capacities")
                util_df = pd.DataFrame({
                    "resource": ["Budget", "Staff-hours", "Bed-days"],
                    "used": [kpis["objective_total_cost"], kpis["staff_used"], kpis["beds_used"]],
                    "capacity": [cost_params["annual_budget"], cost_params["annual_staff_hours_capacity"], cost_params["annual_bed_days_capacity"]],
                })
                # build normalized values
                util_df["unused"] = (util_df["capacity"] - util_df["used"]).clip(lower=0)
                util_long = util_df.melt(id_vars=["resource"], value_vars=["used", "unused"], var_name="part", value_name="value")
                util_chart = alt.Chart(util_long).mark_bar().encode(
                    x=alt.X("value:Q", stack="normalize", title="Utilization"),
                    y=alt.Y("resource:N", title="Resource"),
                    color=alt.Color("part:N", title=""),
                    tooltip=["resource", "part", alt.Tooltip("value:Q", format=",")]
                )
                st.altair_chart(util_chart, use_container_width=True)

                # C) Budget breakdown pie
                st.markdown("#### Budget breakdown")
                bd = kpis["cost_breakdown"]
                bd_df = pd.DataFrame({
                    "component": ["Variable", "Equipment", "Staff", "Bed"],
                    "cost": [bd["variable_cost"], bd["equipment_cost"], bd["staff_cost"], bd["bed_cost"]],
                })
                # Donut chart in Altair
                bd_df["angle"] = bd_df["cost"] / max(1.0, bd_df["cost"].sum()) * 2 * 3.14159
                bd_df["color"] = bd_df["component"]
                donut = alt.Chart(bd_df).mark_arc(innerRadius=60).encode(
                    theta="angle:Q",
                    color="color:N",
                    tooltip=["component:N", alt.Tooltip("cost:Q", format=",")]
                )
                st.altair_chart(donut, use_container_width=False)

                # ------------- binding info -------------
                st.markdown("#### Constraint binding status")
                st.write(kpis["binding"])

                # Friendly hint if infeasible / zero allocation
                if kpis["solver_status"] != "Optimal":
                    st.warning("Optimization did not find an optimal solution. Consider loosening budget/staff/bed capacities or lowering demand.")
                if kpis["patients_allocated"] < kpis["demand_required"]:
                    st.info("Demand shortfall detected. You may need to increase capacities or re-balance unit costs/weights.")
            except Exception as e:
                st.error(str(e))


with tabs[3]:
    st.subheader("Uncertainty in Forecast (80% Prediction Interval)")

    if "forecast_result" not in st.session_state:
        st.info("Run the forecast in Tab 2 first.")
    else:
        fr = st.session_state["forecast_result"]
        df = fr.forecast_df

        st.dataframe(df, use_container_width=True)

        chart = alt.Chart(df).mark_line(point=True).encode(
            x="year:Q",
            y="predicted_patients:Q"
        )

        band = alt.Chart(df).mark_area(opacity=0.3).encode(
            x="year:Q",
            y="lower_80:Q",
            y2="upper_80:Q"
        )

        st.altair_chart(band + chart, use_container_width=True)

with tabs[4]:
    st.subheader("Scenario Analysis (5 Scenario Comparison)")

    if "forecast_total" not in st.session_state:
        st.info("Run forecasting first.")
    else:
        base = st.session_state["forecast_total"]
        results = run_scenarios(protocols_df, cost_params, base)
        summary = scenario_summary(results)

        st.write("### Scenario Table")
        st.dataframe(summary, use_container_width=True)

        st.write("### Total Cost by Scenario")
        cost_chart = (
            alt.Chart(summary)
            .mark_bar()
            .encode(
                x=alt.X("scenario:N", sort=None),
                y=alt.Y("total_cost:Q"),
                color="scenario:N",
            )
        )
        st.altair_chart(cost_chart, use_container_width=True)

        st.write("### Allocation vs Demand")
        alloc_chart = (
            alt.Chart(summary)
            .mark_circle(size=150)
            .encode(
                x="demand:Q",
                y="allocated:Q",
                color="scenario:N",
                tooltip=["scenario", "demand", "allocated"]
            )
        )
        st.altair_chart(alloc_chart, use_container_width=True)


with tabs[5]:
    st.subheader("Sensitivity Analysis")
    st.caption("Showing ±10% variation of key variables and their impact on total cost.")

    if "forecast_total" not in st.session_state:
        st.info("Run forecasting first.")
    else:
        base_demand = st.session_state["forecast_total"]
        # Run sensitivity analysis
        df_raw = sensitivity_analysis(protocols_df, cost_params, base_demand)

        _, base_kpis = optimize_allocation(
            protocols_df, cost_params, base_demand
        )
        baseline_cost = base_kpis["objective_total_cost"]

        # Transform for tornado chart
        df_tornado = tornado_transform(df_raw, baseline_cost)


        st.write("### Sensitivity Table")
        st.dataframe(df_raw, use_container_width=True)

        st.write("### Tornado Chart (Δ Total Cost)")
        
        chart = (
            alt.Chart(df_tornado)
            .mark_bar()
            .encode(
                x=alt.X("delta_cost:Q", title="Change in Total Cost"),
                y=alt.Y("parameter:N", sort='-x'),
                color="change:N",
                tooltip=["parameter", "change", "delta_cost"]
            )
        )

        st.altair_chart(chart, use_container_width=True)

