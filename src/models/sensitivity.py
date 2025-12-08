import pandas as pd
from src.models.optimize_lp import optimize_allocation

def sensitivity_analysis(protocols_df, cost_params, baseline, variation=0.10):
    params = ["annual_budget", "annual_staff_hours_capacity", "annual_bed_days_capacity"]
    results = []

    for p in params:
        for direction, label in [(1 + variation, "high"), (1 - variation, "low")]:
            modified = cost_params.copy()
            modified[p] = cost_params[p] * direction

            _, kpis = optimize_allocation(
                protocols_df=protocols_df,
                cost_params=modified,
                forecast_patients=baseline
            )

            results.append({
                "parameter": p,
                "change": label,
                "total_cost": kpis["objective_total_cost"],
                "allocated": kpis["patients_allocated"],
            })

    return pd.DataFrame(results)
