
import pandas as pd
from src.models.mcdm import score_protocols

def test_scoring_shapes_and_order():
    df = pd.DataFrame({
        "protocol_id": ["A","B"],
        "name": ["P-A","P-B"],
        "condition": ["X","X"],
        "efficacy_rate": [0.8, 0.6],
        "adverse_event_rate": [0.05, 0.1],
        "cost_per_patient": [4000, 3000],
        "staff_hours_per_patient": [5, 6],
        "bed_days_per_patient": [0.4, 0.5],
        "training_hours_initial": [20, 20],
        "equipment_cost_annual": [10000, 10000],
        "patients_per_year": [1000, 1000],
        "availability_score": [0.9, 0.8],
        "evidence_level": [4,3]
    })
    scored, _ = score_protocols(df)
    assert "composite_score" in scored.columns
    # Higher efficacy + lower adverse events favors A
    assert scored.iloc[0]["protocol_id"] == "A"
