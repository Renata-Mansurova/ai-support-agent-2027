import mlflow
from mlflow.tracking import MlflowClient

from app.agent_candidate_2 import SYSTEM_PROMPT
from app.mlflow_model_2 import SupportAgentModel2

MODEL_NAME = "ai-support-agent-candidate"
EXPERIMENT_NAME = "ai-support-agent-evaluation"
MIN_PASS_RATE = 0.95

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment(EXPERIMENT_NAME)

def register_candidate_2():

    client = MlflowClient()

    experiment = client.get_experiment_by_name(EXPERIMENT_NAME)

    runs = client.search_runs(
        experiment_ids=[experiment.experiment_id],
        filter_string="attributes.status = 'FINISHED'",
        order_by=["attributes.start_time DESC"],
        max_results=100
    )

    candidate_runs = [
        run for run in runs
        if run.data.params.get("agent_version") == "candidate_2"
        and run.data.params.get("eval_dataset") == "eval/cases.jsonl"
    ]

    if not candidate_runs:
        raise RuntimeError("Результат Candidate 2 не найден в MLflow")

    eval_run = candidate_runs[0]

    pass_rate = eval_run.data.metrics.get("pass_rate", 0)
    cases_count = eval_run.data.metrics.get("cases_count", 0)

    if pass_rate < MIN_PASS_RATE:
        raise RuntimeError(
            f"Публикация заблокирована: pass_rate={pass_rate:.2%}"
        )
    
    versions = client.search_model_versions(
        f"name='{MODEL_NAME}'"
    )

    for version in versions:
        registered_run = client.get_run(version.run_id)

        source_eval_run_id = registered_run.data.params.get(
            "source_eval_run_id"
        )

        if source_eval_run_id == eval_run.info.run_id:
            print(
                f"Эта оценка уже опубликована "
                f"в версии {version.version}"
            )
            return

    with mlflow.start_run(run_name="candidate-registry-2"):

        mlflow.log_params({
            "agent_version": "candidate_2",
            "prompt_version": "candidate-2",
            "provider_model": "qwen3.6-27b",
            "eval_cases": int(cases_count),
            "eval_pass_rate": pass_rate,
            "source_eval_run_id": eval_run.info.run_id
        })

        mlflow.log_text(
            SYSTEM_PROMPT,
            "prompt/system_prompt.txt"
        )

        mlflow.pyfunc.log_model(
            name="support-agent-candidate-2",
            python_model=SupportAgentModel2(),
            code_paths=["app", "data"],
            registered_model_name=MODEL_NAME,
            pip_requirements=[
                "mlflow==3.18.2",
                "pydantic==2.14.4",
                "python-dotenv",
                "pandas"
            ]
        )

    print(f"Модель зарегистрирована: {MODEL_NAME}")
    print(f"Evaluation pass rate: {pass_rate:.2%}")
    print(f"Evaluation cases: {cases_count}")

if __name__ == "__main__":
    register_candidate_2()