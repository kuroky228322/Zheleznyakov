"""П9: офлайн-метрики приёмки (ТЗ 9.2). Чистый Python — без внешних зависимостей."""
from __future__ import annotations

import math


def ndcg_at_k(relevance: list[float], scores: list[float], k: int = 10) -> float:
    order = sorted(range(len(scores)), key=lambda i: -scores[i])[:k]
    dcg = sum(relevance[i] / math.log2(rank + 2) for rank, i in enumerate(order))
    ideal = sorted(relevance, reverse=True)[:k]
    idcg = sum(rel / math.log2(rank + 2) for rank, rel in enumerate(ideal))
    return round(dcg / idcg, 6) if idcg > 0 else 0.0


def roc_auc(y_true: list[int], scores: list[float]) -> float:
    positives = sum(y_true)
    negatives = len(y_true) - positives
    if positives == 0 or negatives == 0:
        return 0.0
    order = sorted(range(len(scores)), key=lambda i: scores[i])
    ranks = [0.0] * len(scores)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and scores[order[j + 1]] == scores[order[i]]:
            j += 1
        average = (i + j) / 2.0 + 1.0
        for idx in order[i : j + 1]:
            ranks[idx] = average
        i = j + 1
    sum_pos = sum(ranks[i] for i in range(len(y_true)) if y_true[i] == 1)
    return round((sum_pos - positives * (positives + 1) / 2.0) / (positives * negatives), 6)


def brier(y_true: list[int], probabilities: list[float]) -> float:
    return round(sum((p - y) ** 2 for y, p in zip(y_true, probabilities)) / len(y_true), 6)


def ece(y_true: list[int], probabilities: list[float], bins: int = 10) -> float:
    total = len(y_true)
    error = 0.0
    for b in range(bins):
        lo, hi = b / bins, (b + 1) / bins
        idx = [i for i, p in enumerate(probabilities) if lo <= p < hi or (b == bins - 1 and p == 1.0)]
        if not idx:
            continue
        acc = sum(y_true[i] for i in idx) / len(idx)
        conf = sum(probabilities[i] for i in idx) / len(idx)
        error += len(idx) / total * abs(acc - conf)
    return round(error, 6)


def wape(y_true: list[float], y_pred: list[float]) -> float:
    denominator = sum(abs(y) for y in y_true)
    if denominator == 0:
        return 0.0
    return round(sum(abs(y - p) for y, p in zip(y_true, y_pred)) / denominator, 6)


def coverage_pi(y_true: list[float], lower: list[float], upper: list[float]) -> float:
    hits = sum(1 for y, lo, hi in zip(y_true, lower, upper) if lo <= y <= hi)
    return round(hits / len(y_true), 6)
