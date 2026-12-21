import mlflow
from mlflow.tracking import MlflowClient

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("ai-support-agent-evaluation")

client = MlflowClient()

MIN_PASS_RATE = 0.95
AGENT_VERSION = "candidate_2"

def validate():
    experiment = client.get_experiment_by_name(
        "ai-support-agent-evaluation"
    )

    runs = client.search_runs(
        experiment_ids=[experiment.experiment_id],
        filter_string="attributes.status = 'FINISHED'",
        order_by=["attributes.start_time DESC"],
        max_results=100
    )

    candidate_runs = [
        run for run in runs
        if run.data.params.get("agent_version") == AGENT_VERSION
    ]

    if not candidate_runs:
        raise RuntimeError("Оценка Candidate 2 не найдена в MLflow")

    latest_run = candidate_runs[0]
    pass_rate = latest_run.data.metrics.get("pass_rate", 0)

    print(f"Candidate: {AGENT_VERSION}")
    print(f"Pass rate: {pass_rate:.2%}")
    print(f"Required: {MIN_PASS_RATE:.2%}")

    if pass_rate >= MIN_PASS_RATE:
        print("VALIDATION PASSED")
        return True

    print("VALIDATION FAILED")
    return False

if __name__ == "__main__":
    validate()