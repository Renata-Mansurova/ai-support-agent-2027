from app.agent import run_agent

print("ИИ-агент поддержки онлайн-курсов")
print("Для выхода введи: выход\n")

while True:
    user_message = input("Покупатель: ").strip()

    if user_message.lower() in ("выход", "exit", "quit"):
        print("Работа агента завершена.")
        break

    if not user_message:
        continue

    try:
        answer = run_agent(user_message)
        print(f"\nАгент: {answer}\n")
    except Exception as e:
        print(f"\nОшибка: {e}\n")