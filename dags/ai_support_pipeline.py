from datetime import datetime

from airflow import DAG
from airflow.providers.docker.operators.docker import DockerOperator
import os 

with DAG(
    dag_id="ai_support_agent_pipeline",
    description="AI Support Agent MLOps pipeline",
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
    tags=["mlops", "ai-support-agent"],
) as dag:

    run_pipeline = DockerOperator(
        task_id="prepare_evaluate_validate_publish",
        image="ai-support-agent:latest",
        command="python -c \"import sys; sys.path.insert(0, '/app'); sys.path.insert(0, '/app/pipeline'); from pipeline.run_pipeline import run_pipeline; sys.exit(0 if run_pipeline() else 1)\"",
        docker_url="unix://var/run/docker.sock",
        network_mode="bridge",
        auto_remove="success",
        mount_tmp_dir=False,
        working_dir="/app",
        environment={
            "API_TOKEN": os.environ.get('API_TOKEN', ''),
        }

    )