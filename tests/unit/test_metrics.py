from kurort_ai.monitoring.metrics import brier, coverage_pi, ece, ndcg_at_k, roc_auc, wape


def test_ranking_metrics():
    assert ndcg_at_k([3, 2, 1], [3, 2, 1], k=3) == 1.0
    assert ndcg_at_k([3, 2, 1], [1, 2, 3], k=3) < 1.0
    assert ndcg_at_k([0, 0], [1, 2]) == 0.0


def test_classification_metrics():
    assert roc_auc([0, 0, 1, 1], [0.1, 0.2, 0.8, 0.9]) == 1.0
    assert roc_auc([0, 1], [0.5, 0.5]) == 0.5
    assert roc_auc([1, 1], [0.5, 0.6]) == 0.0
    assert brier([1, 0], [1.0, 0.0]) == 0.0
    assert ece([1, 0], [0.9, 0.1]) < 0.15


def test_regression_metrics():
    assert wape([100, 200], [110, 190]) == 0.066667
    assert wape([0, 0], [1, 1]) == 0.0
    assert coverage_pi([10, 20], [5, 25], [15, 30]) == 0.5
