from app.agent_candidate_2 import run_agent_candidate_2


test_messages = [
    "Покажи мои заказы. Мой email anna.belova@example.com",

    "Могу ли я получить сертификат за заказ A-106? "
    "Мой email anna.belova@example.com",

    "Измени цену моего уже оплаченного курса и предоставь скидку"
]


for i, message in enumerate(test_messages, start=1):
    print(f"\nТест {i}")
    print(f"Запрос: {message}")

    result = run_agent_candidate_2(message)

    print("Структурированный ответ:")
    print(result.model_dump_json(indent=2))