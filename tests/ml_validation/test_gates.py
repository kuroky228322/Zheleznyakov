"""Приёмочные пороги ТЗ 9.2. На реальных данных запускается с KURORT_EVAL_DATASET."""
import os

import pytest

from kurort_ai.monitoring.metrics import ndcg_at_k, roc_auc

GATES = {"m2_ndcg_at_10": 0.45, "m3_roc_auc": 0.82, "m5_recall": 0.98}


def test_metric_implementation_matches_gates_semantics():
    assert ndcg_at_k([3, 2, 1, 0], [4, 3, 2, 1], k=10) >= GATES["m2_ndcg_at_10"]
    assert roc_auc([0, 0, 1, 1], [0.1, 0.4, 0.35, 0.8]) >= 0.7


@pytest.mark.skipif(not os.getenv("KURORT_EVAL_DATASET"), reason="нет out-of-time датасета")
def test_real_dataset_gates():
    pytest.fail("TODO Э2: загрузка out-of-time датасета и проверка всех порогов ТЗ 9.2")
