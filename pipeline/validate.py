
import mlflow
from mlflow.tracking import MlflowClient

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("ai-support-agent-evaluation")

client = MlflowClient()

MIN_PASS_RATE = 0.95
AGENT_VERSION = "candidate_2"
EXPECTED_CASES = 20


def validate():
    experiment = client.get_experiment_by_name(
        "ai-support-agent-evaluation"
    )

    if experiment is None:
        raise RuntimeError("MLflow experiment не найден")

    runs = client.search_runs(
        experiment_ids=[experiment.experiment_id],
        filter_string=(
            "params.agent_version = 'candidate_2'"
            "AND params.eval_dataset = 'eval/cases.jsonl'"
        ),
        order_by=["attributes.start_time DESC"],
        max_results=100
    )

    if not runs:
        raise RuntimeError("Оценка Candidate 2 не найдена в MLflow")

    # Берём именно последний запуск, а не старый успешный.
    latest_run = runs[0]

    print(f"Run ID: {latest_run.info.run_id}")
    print(f"Run status: {latest_run.info.status}")

    if latest_run.info.status != "FINISHED":
        raise RuntimeError(
            "Последний eval Candidate 2 не завершился успешно. "
            "Публикация заблокирована."
        )

    params = latest_run.data.params
    metrics = latest_run.data.metrics

    cases_count = int(params.get("cases_count", 0))
    pass_rate = metrics.get("pass_rate", 0)

    print(f"Candidate: {AGENT_VERSION}")
    print(f"Cases evaluated: {cases_count}/{EXPECTED_CASES}")
    print(f"Pass rate: {pass_rate:.2%}")
    print(f"Required: {MIN_PASS_RATE:.2%}")

    if cases_count != EXPECTED_CASES:
        raise RuntimeError(
            f"Неполная оценка: {cases_count}/{EXPECTED_CASES}. "
            "Публикация заблокирована."
        )

    if pass_rate < MIN_PASS_RATE:
        print("VALIDATION FAILED")
        return False

    print("VALIDATION PASSED")
    return True

if __name__ == "__main__":
    validate()
