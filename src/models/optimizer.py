import pandas as pd

def apply_constraints(scored_df: pd.DataFrame,
                      annual_budget: float,
                      annual_staff_hours_capacity: float,
                      annual_bed_days_capacity: float,
                      staff_hour_cost: float,
                      bed_day_cost: float) -> pd.DataFrame:
    df = scored_df.copy()

    df["annual_staff_hours_total"] = df["patients_per_year"] * df["staff_hours_per_patient"]
    df["annual_bed_days_total"]   = df["patients_per_year"] * df["bed_days_per_patient"]
    df["annual_variable_cost"]    = (
        df["patients_per_year"] * (
            df["cost_per_patient"] +
            df["staff_hours_per_patient"] * staff_hour_cost +
            df["bed_days_per_patient"] * bed_day_cost
        )
    )
    df["annual_total_cost"] = df["equipment_cost_annual"] + df["annual_variable_cost"]

    feasible = df[
        (df["annual_total_cost"] <= annual_budget) &
        (df["annual_staff_hours_total"] <= annual_staff_hours_capacity) &
        (df["annual_bed_days_total"] <= annual_bed_days_capacity)
    ].copy()

    if "composite_score" in feasible.columns:
        feasible = feasible.sort_values("composite_score", ascending=False)
    return feasible
