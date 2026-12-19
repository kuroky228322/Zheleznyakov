# Offline-bundle (вариант В4, air-gapped)

Состав поставки:
1. `images.tar` — все образы (api, worker, postgres, clickhouse, redis, minio, monitoring).
2. `charts/` — Helm-чарты с values для закрытого контура.
3. `models/` — подписанные артефакты + ONNX + локальная LLM (GGUF).
4. `migrations/` — SQL/Alembic.
5. `MANIFEST.sha256` — контрольные суммы всех файлов.

Проверка перед установкой:
```bash
sha256sum -c MANIFEST.sha256
docker load -i images.tar
helm upgrade --install kurort ./charts/kurort-ai -n kurort --create-namespace
```
