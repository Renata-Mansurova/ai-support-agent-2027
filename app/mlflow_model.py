import mlflow.pyfunc
import pandas as pd

from app.agent_candidate import run_agent_candidate

class SupportAgentModel(mlflow.pyfunc.PythonModel):

    def predict(self, context, model_input: pd.DataFrame, params=None) -> list[dict]:
        results = []

        for message in model_input["message"]:
            response = run_agent_candidate(message)
            results.append(response.model_dump())

        return results