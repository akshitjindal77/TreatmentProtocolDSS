from src.models.mcdm import weight_vector, DEFAULT_WEIGHTS

def test_weight_normalization_sums_to_one():
    w_norm = weight_vector(DEFAULT_WEIGHTS)
    total = sum(w_norm.values())
    assert abs(total - 1.0) < 1e-6, "Normalized weights should sum to 1"
