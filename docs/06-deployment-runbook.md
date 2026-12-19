# Runbook: подготовка и развертывание

## Чек-лист
- [ ] T−30: договоры поручения обработки ПДн, согласия, уведомление РКН, модель угроз, приказы
- [ ] T−14: provisioning, hardening, Vault, TLS, бэкапы + тест восстановления, SIEM/DLP/KESL
- [ ] T−7: миграции, backfill ≥ 24 мес, сверка с АИС, DQ-gate, bootstrap Feature Store
- [ ] T−5: обучение, прогон ПМИ §2, калибровка порогов, регистрация и подпись артефактов
- [ ] T−3: сборка образов, SBOM, Trivy, offline-bundle (для В4), манифест SHA-256
- [ ] T−1: smoke с sandbox внешних систем, нагрузочный тест, проверка алертов, «учебный откат»
- [ ] T0: shadow → canary 5 % → 25 % → 100 %
- [ ] T+30: отчёт ОЭ, акт, передача документации

## Команды (В1, on-prem один узел)
```bash
cp .env.example .env
docker compose -f infra/docker-compose.yml up -d
python -m pip install -e ".[api]"
python -m uvicorn services.api.main:app --host 0.0.0.0 --port 8080
curl -s localhost:8080/healthz
```

## Команды (В2, Kubernetes)
```bash
helm upgrade --install kurort infra/helm -n kurort --create-namespace -f infra/helm/values.yaml
kubectl -n kurort rollout status deploy/kurort-api
```

## Откат (≤ 5 мин)
1. `KURORT_LLM_ENABLED=0`, feature-flag ранжировщика на предыдущую версию.
2. `helm rollback kurort <rev>` / переключение тега образа.
3. При повреждении данных — восстановление pgBackRest (RPO ≤ 15 мин).
4. Запись инцидента в реестр, уведомление офицера ИБ и врача-консультанта.

## Требования к среде
Astra Linux SE 1.8 (обязательная проверка совместимости), Ubuntu 22.04 / РЕД ОС 8; Docker 24+;
K8s 1.29+; PostgreSQL 15+ (pgvector); ClickHouse 24+; Redis 7; Python 3.11.
