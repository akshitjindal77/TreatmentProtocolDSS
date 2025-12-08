import pandas as pd
import numpy as np
from src.models.optimize_lp import optimize_allocation

def sensitivity_analysis(protocols_df, cost_params, baseline_demand, variation=0.10):
    """
    Performs sensitivity analysis by varying key operational and cost parameters.
    """
    parameters = {
        "annual_budget": ("config", "annual_budget"),
        "annual_staff_hours_capacity": ("config", "annual_staff_hours_capacity"),
        "annual_bed_days_capacity": ("config", "annual_bed_days_capacity"),

        "staff_hour_cost": ("cost", "staff_hour_cost"),
        "bed_day_cost": ("cost", "bed_day_cost"),

        # pseudo-parameter: vary demand for robustness
        "forecast_patients": ("demand", None),
    }

    results = []

    for param_name, (ptype, key) in parameters.items():
        for direction, label in [(1 + variation, "high"), (1 - variation, "low")]:

            modified_costs = cost_params.copy()

            # Modify configuration parameters
            if ptype == "config":
                modified_costs[key] = cost_params[key] * direction
                demand = baseline_demand

            # Modify cost parameters
            elif ptype == "cost":
                modified_costs[key] = cost_params[key] * direction
                demand = baseline_demand

            # Modify demand directly
            elif ptype == "demand":
                demand = int(baseline_demand * direction)

            # Run optimization
            alloc, kpis = optimize_allocation(
                protocols_df=protocols_df,
                cost_params=modified_costs,
                forecast_patients=demand,
            )

            results.append({
                "parameter": param_name,
                "change": label,
                "total_cost": kpis["objective_total_cost"],
                "allocated": kpis["patients_allocated"],
                "demand_used": demand,
            })

    return pd.DataFrame(results)


def tornado_transform(df, baseline_cost):
    """
    Returns a DataFrame formatted for a tornado chart.
    Computes delta in total cost relative to baseline.
    """
    rows = []

    for _, r in df.iterrows():
        delta = r["total_cost"] - baseline_cost
        rows.append({
            "parameter": r["parameter"],
            "change": r["change"],
            "delta_cost": delta,
        })

    return pd.DataFrame(rows)
