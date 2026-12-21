import mlflow.pyfunc
import pandas as pd

MODEL_URI = "models:/ai-support-agent-candidate/4"

print("Загружаем зарегистрированную модель...")
model = mlflow.pyfunc.load_model(MODEL_URI)

print("Модель загружена. Проверяем запрос...")
result = model.predict(
    pd.DataFrame({
        "message": [
            "Покажи мои заказы. Мой email anna.belova@example.com"
        ]
    })
)

print("\nРезультат:")
print(result)