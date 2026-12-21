import mlflow
from app.agent_candidate import SYSTEM_PROMPT
from app.mlflow_model import SupportAgentModel

MODEL_NAME = "ai-support-agent-candidate"

with mlflow.start_run(run_name="candidate-registry-v1"):

    mlflow.log_params({
        "agent_version": "candidate",
        "prompt_version": "candidate-v1",
        "provider_model": "qwen3.6-27b",
        "eval_cases": 20,
        "eval_pass_rate": 1.0
    })

    mlflow.log_text(
        SYSTEM_PROMPT,
        "prompt/system_prompt.txt"
    )

    mlflow.pyfunc.log_model(
        name="support-agent-candidate",
        python_model=SupportAgentModel(),
        code_paths=["app", "data"],
        registered_model_name=MODEL_NAME,
        pip_requirements=[
            "mlflow==3.18.2",
            "pydantic==2.14.4",
            "python-dotenv"
        ]
    )

print(f"Модель зарегистрирована: {MODEL_NAME}")