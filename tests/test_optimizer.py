import pandas as pd
from src.models.optimizer import apply_constraints

def test_apply_constraints_filters_infeasible_and_keeps_feasible():
    # Minimal DF with just the columns optimizer needs
    df = pd.DataFrame([
        {   # Feasible case
            "protocol_id": "FEAS",
            "name": "Feasible Proto",
            "condition": "X",
            "patients_per_year": 100,
            "staff_hours_per_patient": 5.0,   # 100 * 5   = 500 staff hours total
            "bed_days_per_patient": 0.2,      # 100 * 0.2 = 20 bed-days total
            "cost_per_patient": 3000.0,
            "equipment_cost_annual": 10000.0,
        },
        {   # Infeasible case (blows budget & capacities)
            "protocol_id": "INFEAS",
            "name": "Infeasible Proto",
            "condition": "X",
            "patients_per_year": 2000,
            "staff_hours_per_patient": 20.0,  # 2000 * 20  = 40,000 staff hours
            "bed_days_per_patient": 2.0,      # 2000 * 2   = 4,000 bed-days
            "cost_per_patient": 8000.0,
            "equipment_cost_annual": 500000.0,
        },
    ])

    feasible = apply_constraints(
        scored_df=df,
        annual_budget=500_000.0,
        annual_staff_hours_capacity=10_000.0,
        annual_bed_days_capacity=2_000.0,
        staff_hour_cost=60.0,
        bed_day_cost=1_000.0,
    )

    # Should only keep the feasible one
    kept = set(feasible["protocol_id"].tolist())
    assert "FEAS" in kept, "Feasible protocol should be retained"
    assert "INFEAS" not in kept, "Infeasible protocol should be filtered out"

    # Sanity: optimizer should compute these columns
    for col in ["annual_staff_hours_total", "annual_bed_days_total", "annual_variable_cost", "annual_total_cost"]:
        assert col in feasible.columns, f"Expected computed column missing: {col}"
