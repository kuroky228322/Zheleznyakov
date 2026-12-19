"""П9: еженедельный DAG переобучения (Airflow). Каркас — задачи Э2."""
from __future__ import annotations

try:
    from airflow import DAG
    from airflow.operators.python import PythonOperator
except ImportError:  # Airflow не установлен в dev-контуре
    DAG = None

STEPS = ("ingest", "dq_gate", "label_builder", "dataset_version", "train", "validate", "register", "promote")


def step(name: str) -> str:
    return "step:" + name


if DAG is not None:
    from datetime import datetime

    with DAG("kurort_train_weekly", start_date=datetime(2026, 12, 1), schedule="@weekly", catchup=False) as dag:
        previous = None
        for name in STEPS:
            task = PythonOperator(task_id=name, python_callable=step, op_kwargs={"name": name})
            if previous is not None:
                previous >> task
            previous = task
