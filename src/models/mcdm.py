from typing import Dict, Tuple
import numpy as np
import pandas as pd

# benefit ↑ vs cost ↓ criteria
CRITERIA_TYPES = {
    "efficacy_rate": "benefit",
    "adverse_event_rate": "cost",
    "cost_per_patient": "cost",
    "staff_hours_per_patient": "cost",
    "bed_days_per_patient": "cost",
    "availability_score": "benefit",
    "evidence_level": "benefit",
}

DEFAULT_WEIGHTS = {
    "efficacy_rate": 0.30,
    "adverse_event_rate": 0.15,
    "cost_per_patient": 0.20,
    "staff_hours_per_patient": 0.12,
    "bed_days_per_patient": 0.08,
    "availability_score": 0.08,
    "evidence_level": 0.07,
}

def _min_max_scale(series: pd.Series, invert: bool = False) -> pd.Series:
    s = series.astype(float)
    min_v, max_v = s.min(), s.max()
    if max_v == min_v:
        norm = pd.Series(0.5, index=s.index)  # neutral if constant
    else:
        norm = (s - min_v) / (max_v - min_v)
    return 1.0 - norm if invert else norm

def weight_vector(weights: Dict[str, float]) -> Dict[str, float]:
    total = sum(max(0.0, float(w)) for w in weights.values())
    if total == 0:
        return {k: 1.0 / len(weights) for k in weights}
    return {k: float(w) / total for k, w in weights.items()}

def score_protocols(df: pd.DataFrame,
                    weights: Dict[str, float] = None
                   ) -> Tuple[pd.DataFrame, Dict[str, float]]:
    if weights is None:
        weights = DEFAULT_WEIGHTS.copy()
    w = weight_vector(weights)

    scored = df.copy()
    for crit, ctype in CRITERIA_TYPES.items():
        invert = (ctype == "cost")
        scored[f"norm_{crit}"] = _min_max_scale(scored[crit], invert=invert)

    score = np.zeros(len(scored))
    for crit in CRITERIA_TYPES:
        score += scored[f"norm_{crit}"].values * w[crit]
    scored["composite_score"] = score
    scored = scored.sort_values("composite_score", ascending=False)
    return scored, w
