# src/models/optimize_lp.py
from __future__ import annotations
import pandas as pd
from typing import Dict, Tuple
import pulp


def optimize_allocation(
    protocols_df: pd.DataFrame,
    cost_params: Dict[str, float],
    forecast_patients: int,
    scenario_factor: float = 1.0,
) -> Tuple[pd.DataFrame, Dict[str, float]]:
    """
    LP: allocate number of patients to each protocol to minimize total cost
    subject to budget/staff/bed capacities. Variables are continuous (#patients).
    We also add equipment_cost_annual (fixed) if any patients are assigned.

    Required protocol columns:
      protocol_id, name, cost_per_patient, staff_hours_per_patient, bed_days_per_patient, equipment_cost_annual
    cost_params must include:
      annual_budget, annual_staff_hours_capacity, annual_bed_days_capacity, staff_hour_cost, bed_day_cost
    """
    req_cols = [
        "protocol_id", "name", "cost_per_patient",
        "staff_hours_per_patient", "bed_days_per_patient", "equipment_cost_annual",
    ]
    missing = [c for c in req_cols if c not in protocols_df.columns]
    if missing:
        raise ValueError(f"Missing columns in protocols_df: {missing}")

    demand = max(0, int(round(forecast_patients * float(scenario_factor))))
    N = len(protocols_df)

    m = pulp.LpProblem("ProtocolAllocation", pulp.LpMinimize)

    # decision vars
    x = {i: pulp.LpVariable(f"x_{i}", lowBound=0, cat="Continuous") for i in range(N)}  # patients
    y = {i: pulp.LpVariable(f"y_{i}", lowBound=0, upBound=1, cat="Binary") for i in range(N)}  # used or not
    bigM = max(demand, 1)

    # objective components (symbolic so we can inspect each part later)
    var_cost_terms, equip_cost_terms, staff_cost_terms, bed_cost_terms = [], [], [], []
    for i, row in protocols_df.reset_index(drop=True).iterrows():
        var_cost_terms.append(row["cost_per_patient"] * x[i])
        equip_cost_terms.append(row["equipment_cost_annual"] * y[i])
        staff_cost_terms.append(row["staff_hours_per_patient"] * x[i] * cost_params["staff_hour_cost"])
        bed_cost_terms.append(row["bed_days_per_patient"] * x[i] * cost_params["bed_day_cost"])
        # link if x>0 then y=1
        m += x[i] <= bigM * y[i]

    total_cost_expr = pulp.lpSum(var_cost_terms + equip_cost_terms + staff_cost_terms + bed_cost_terms)
    m += total_cost_expr

    # constraints
    m += pulp.lpSum([x[i] for i in range(N)]) >= demand, "demand"
    m += pulp.lpSum([protocols_df.iloc[i]["staff_hours_per_patient"] * x[i] for i in range(N)]) \
         <= cost_params["annual_staff_hours_capacity"], "staff_cap"
    m += pulp.lpSum([protocols_df.iloc[i]["bed_days_per_patient"] * x[i] for i in range(N)]) \
         <= cost_params["annual_bed_days_capacity"], "bed_cap"
    m += total_cost_expr <= cost_params["annual_budget"], "budget_cap"

    # solve
    m.solve(pulp.PULP_CBC_CMD(msg=False))
    status = pulp.LpStatus[m.status]

    # allocation table
    alloc_rows = []
    for i, row in protocols_df.reset_index(drop=True).iterrows():
        xi = max(0.0, pulp.value(x[i]) or 0.0)
        yi = max(0.0, pulp.value(y[i]) or 0.0)
        alloc_rows.append({
            "protocol_id": row["protocol_id"],
            "name": row["name"],
            "patients_allocated": int(round(xi)),
            "use_protocol": int(round(yi)),
            "cost_per_patient": row["cost_per_patient"],
            "staff_hours_per_patient": row["staff_hours_per_patient"],
            "bed_days_per_patient": row["bed_days_per_patient"],
        })
    alloc_df = pd.DataFrame(alloc_rows)
    total_patients = int(alloc_df["patients_allocated"].sum()) if len(alloc_df) else 0

    # realized resource totals & cost parts (evaluated at solution)
    def _val(expr):
        v = pulp.value(expr)
        return float(v) if v is not None else 0.0

    var_cost = _val(pulp.lpSum(var_cost_terms))
    equip_cost = _val(pulp.lpSum(equip_cost_terms))
    staff_cost = _val(pulp.lpSum(staff_cost_terms))
    bed_cost = _val(pulp.lpSum(bed_cost_terms))
    total_cost = var_cost + equip_cost + staff_cost + bed_cost

    staff_used = _val(pulp.lpSum([protocols_df.iloc[i]["staff_hours_per_patient"] * x[i] for i in range(N)]))
    beds_used  = _val(pulp.lpSum([protocols_df.iloc[i]["bed_days_per_patient"] * x[i] for i in range(N)]))

    # binding checks (approx)
    eps = 1e-6
    budget_binding = abs(total_cost - float(cost_params["annual_budget"])) <= eps if status == "Optimal" else False
    staff_binding  = abs(staff_used - float(cost_params["annual_staff_hours_capacity"])) <= eps if status == "Optimal" else False
    beds_binding   = abs(beds_used - float(cost_params["annual_bed_days_capacity"])) <= eps if status == "Optimal" else False

    kpis = {
        "solver_status": status,
        "scenario_factor": float(scenario_factor),
        "demand_required": demand,
        "patients_allocated": total_patients,
        "objective_total_cost": round(total_cost, 2),

        "cost_breakdown": {
            "variable_cost": round(var_cost, 2),
            "equipment_cost": round(equip_cost, 2),
            "staff_cost": round(staff_cost, 2),
            "bed_cost": round(bed_cost, 2),
        },

        "budget_used_pct": round(100 * total_cost / max(1.0, float(cost_params["annual_budget"])), 2),
        "staff_used": round(staff_used, 2),
        "beds_used": round(beds_used, 2),
        "staff_utilization_pct": round(100 * staff_used / max(1.0, float(cost_params["annual_staff_hours_capacity"])), 2),
        "bed_utilization_pct": round(100 * beds_used  / max(1.0, float(cost_params["annual_bed_days_capacity"])), 2),

        "binding": {
            "budget": budget_binding,
            "staff": staff_binding,
            "beds": beds_binding,
        }
    }
    return alloc_df, kpis
