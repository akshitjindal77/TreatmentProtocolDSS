from typing import List
import pandas as pd

REQUIRED_PROTOCOL_COLS = {
    "protocol_id", "name", "condition",
    "efficacy_rate", "adverse_event_rate",
    "cost_per_patient",
    "staff_hours_per_patient", "bed_days_per_patient",
    "training_hours_initial", "equipment_cost_annual",
    "patients_per_year", "availability_score", "evidence_level"
}


REQUIRED_COST_CAPACITY_COLS = {"key", "value"}

def validate_protocols(df: pd.DataFrame) -> List[str]:
    errors = []
    missing = REQUIRED_PROTOCOL_COLS - set(df.columns)
    if missing:
        errors.append(f"Missing required columns: {sorted(missing)}")

    numeric_cols = [
        "efficacy_rate", "adverse_event_rate", "cost_per_patient",
        "staff_hours_per_patient", "bed_days_per_patient",
        "training_hours_initial", "equipment_cost_annual",
        "patients_per_year", "availability_score", "evidence_level"
    ]
    for c in numeric_cols:
        if c in df.columns and not pd.api.types.is_numeric_dtype(df[c]):
            errors.append(f"Column {c} must be numeric.")

    if "efficacy_rate" in df and ((df["efficacy_rate"] < 0) | (df["efficacy_rate"] > 1)).any():
        errors.append("efficacy_rate must be in [0,1].")
    if "adverse_event_rate" in df and ((df["adverse_event_rate"] < 0) | (df["adverse_event_rate"] > 1)).any():
        errors.append("adverse_event_rate must be in [0,1].")
    if "availability_score" in df and ((df["availability_score"] < 0) | (df["availability_score"] > 1)).any():
        errors.append("availability_score must be in [0,1].")
    if "evidence_level" in df and ((df["evidence_level"] < 1) | (df["evidence_level"] > 5)).any():
        errors.append("evidence_level must be in [1,5].")

    return errors

def validate_cost_capacity(df: pd.DataFrame) -> List[str]:
    errors = []
    missing = REQUIRED_COST_CAPACITY_COLS - set(df.columns)
    if missing:
        errors.append(f"Missing required columns: {sorted(missing)}")
    if "value" in df.columns and not pd.api.types.is_numeric_dtype(df["value"]):
        errors.append("value column must be numeric.")
    return errors
