import mlflow
from mlflow.tracking import MlflowClient

mlflow.set_tracking_uri("sqlite:///mlflow.db")

client = MlflowClient()

experiment = client.get_experiment_by_name(
    "ai-support-agent-evaluation"
)

runs = client.search_runs(
    experiment_ids=[experiment.experiment_id],
    filter_string="attributes.status = 'FINISHED'",
    order_by=["attributes.start_time DESC"],
    max_results=100
)

for run in runs:
    if run.data.params.get("agent_version") == "candidate_2":
        print("Run ID:", run.info.run_id)
        print("Run name:", run.data.tags.get("mlflow.runName"))
        print("Start:", run.data.params.get("start"))
        print("Limit:", run.data.params.get("limit"))
        print("Cases count:", run.data.metrics.get("cases_count"))
        print("Passed:", run.data.metrics.get("passed"))
        print("Failed:", run.data.metrics.get("failed"))
        print("Pass rate:", run.data.metrics.get("pass_rate"))
        print("---")
        break