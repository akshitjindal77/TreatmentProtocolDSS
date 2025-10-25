from pathlib import Path
import pandas as pd
from .validator import validate_protocols, validate_cost_capacity


def load_protocols(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    errors = validate_protocols(df)
    if errors:
        raise ValueError("Protocol data validation failed: " + " | ".join(errors))
    return df

def load_cost_capacity(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    errors = validate_cost_capacity(df)
    if errors:
        raise ValueError("Cost/Capacity data validation failed: " + " | ".join(errors))
    return df

def cost_capacity_to_dict(df: pd.DataFrame) -> dict:
    return {row["key"]: float(row["value"]) for _, row in df.iterrows()}
