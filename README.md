# KURORT.AI

ИИ-платформа персонализированного подбора санаторно-курортных программ,
прогнозирования срывов бронирований и загрузки номерного фонда.

> Продукт **не является медицинским изделием**: рекомендации носят информационный
> характер, окончательное решение принимает врач (human-in-the-loop).

Репозиторий: https://github.com/kuroky228322/Zheleznyakov

## Документация
| Документ | Назначение |
|---|---|
| [Техническое задание v1.0](docs/00-tz.md) | основной документ |
| [Глоссарий](docs/01-glossary.md) | термины предметной области |
| [Архитектура и пайплайн](docs/02-architecture.md) | подсистемы, модули, потоки |
| [Контракты данных и признаки](docs/03-data-contract.md) | схемы, словарь признаков |
| [Model cards](docs/04-model-cards/) | паспорта моделей |
| [ПМИ](docs/05-pmi.md) | программа и методика испытаний |
| [Runbook развертывания](docs/06-deployment-runbook.md) | подготовка и ввод в эксплуатацию |
| [ИБ и ПДн](docs/07-security-privacy.md) | 152-ФЗ, роли, модель угроз |
| [OpenAPI](docs/api/openapi.yaml) / [AsyncAPI](docs/api/asyncapi.yaml) / [proto](docs/api/scoring.proto) | контракты |

## Компоненты
| Модуль | Задача | Алгоритм | Код |
|---|---|---|---|
| М1 retriever | отбор кандидатов | content-based baseline (далее two-tower + HNSW) | `src/kurort_ai/models/retriever.py` |
| М2 ranker | Top-N программ | взвешенный baseline (далее CatBoost LambdaMART) | `src/kurort_ai/models/ranker.py` |
| М3 no-show | риск срыва брони | логистическая модель + калибровка | `src/kurort_ai/models/no_show.py` |
| М4 occupancy | прогноз загрузки | сезонный baseline + квантили | `src/kurort_ai/models/occupancy.py` |
| М5 rules | противопоказания | детерминированная онтология, fail-closed | `src/kurort_ai/rules/` |
| М6 explain | объяснения | шаблоны + guardrails (далее локальная LLM + RAG) | `src/kurort_ai/llm/explain.py` |

## Быстрый старт
```bash
python -m pip install -e ".[dev]"
python -m pytest -q --cov --cov-fail-under=80
python -m kurort_ai
```

API (опционально):
```bash
python -m pip install -e ".[api]"
python -m uvicorn services.api.main:app --port 8080
```

Инфраструктура: `make dev-up` (Docker Compose), Helm — `infra/helm`, IaC — `infra/terraform`.

## Статус
Этап Э1: каркас, контракты, baseline-модели и приёмочные метрики. Roadmap — раздел 1 ТЗ.

## Лицензии
Код — MIT, документация — CC BY 4.0. Персональные данные в репозиторий не попадают.
