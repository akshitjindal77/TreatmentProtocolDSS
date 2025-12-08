import pandas as pd
from src.models.optimize_lp import optimize_allocation

def generate_scenarios(baseline):
    return {
        "best_case": baseline * 0.85,
        "mid_low": baseline * 0.95,
        "baseline": baseline,
        "mid_high": baseline * 1.05,
        "worst_case": baseline * 1.20,
    }

def run_scenarios(protocols_df, cost_params, baseline):
    scenarios = generate_scenarios(baseline)
    results = {}

    for name, demand in scenarios.items():
        alloc, kpis = optimize_allocation(
            protocols_df=protocols_df,
            cost_params=cost_params,
            forecast_patients=int(demand),
            scenario_factor=1.0
        )
        results[name] = {"allocation": alloc, "kpis": kpis}

    return results

def scenario_summary(results):
    rows = []
    for name, res in results.items():
        k = res["kpis"]
        rows.append({
            "scenario": name,
            "demand": k["demand_required"],
            "allocated": k["patients_allocated"],
            "total_cost": k["objective_total_cost"],
            "budget_used_pct": k["budget_used_pct"],
            "staff_utilization": k["staff_utilization_pct"],
            "bed_utilization": k["bed_utilization_pct"],
        })
    return pd.DataFrame(rows)
