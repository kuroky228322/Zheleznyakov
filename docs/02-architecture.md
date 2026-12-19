# Архитектура и пайплайн

## Соответствие подсистем ТЗ и кода
| Подсистема (ТЗ §6) | Модуль репозитория | Статус |
|---|---|---|
| П1 Интеграция | `src/kurort_ai/ingest/validate.py` | валидация входа, leakage-guard |
| П2 Данные и признаки | `src/kurort_ai/features/build.py`, `catalog.py` | детерминированный feature vector |
| П3 Разметка | `pipelines/dags/train_weekly.py` | каркас DAG |
| П4 ML-ядро | `src/kurort_ai/models/` | М1–М4 baseline |
| П5 Ограничения | `src/kurort_ai/rules/` | онтология + fail-closed engine |
| П6 Объяснения | `src/kurort_ai/llm/explain.py` | шаблоны + guardrails |
| П7 Оркестрация | `src/kurort_ai/serving/orchestrator.py`, `services/api` | пайплайн + REST |
| П8 Приложения | `services/web`, `services/bot` | заглушки Э2 |
| П9 MLOps | `src/kurort_ai/monitoring/`, `.github/workflows` | метрики, PSI, CI |
| П10 ИБ | `docs/07-security-privacy.md` | регламенты |

## Онлайн-поток
```mermaid
sequenceDiagram
  participant U as Клиент
  participant A as API (П7)
  participant V as Валидация (П1)
  participant R as Rule-engine (П5)
  participant M as ML-ядро (П4)
  participant E as Объяснения (П6)
  U->>A: POST /v1/recommendations
  A->>V: validate_profile + leakage-guard
  A->>R: screen(profile, catalog)
  R-->>A: allowed / restricted / forbidden
  A->>M: retrieve -> rank -> no_show
  M-->>A: scores + reasons
  A->>E: template / RAG+LLM
  A-->>U: items + excluded_by_rules + latency_ms
```

## Бюджет латентности (p95)
| Шаг | Бюджет |
|---|---|
| Валидация + признаки | 20 мс |
| Rule-engine | 20 мс |
| Retriever (ANN) | 30 мс |
| Ranker | 60 мс |
| No-show | 25 мс |
| Сборка ответа + аудит | 45 мс |
| **Итого без LLM** | **≤ 300 мс** |
| LLM-объяснение (async/stream) | первый токен ≤ 2 с |

## Деградации
- ML недоступен → popularity/content-based fallback, `fallback_used=true`.
- Rule-engine недоступен → автодопуск запрещён (fail-closed), эскалация врачу.
- LLM недоступна → шаблонное объяснение из SHAP-факторов.
