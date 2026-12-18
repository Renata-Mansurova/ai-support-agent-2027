from app.db import check_if_certificate

email = input("введите email покупателя: ")
order_id = input("введите ID заказа: ")

result = check_if_certificate(email, order_id)
print("\nРезультат проверки:")

if result["eligible"]:
    if result.get("already_issued"):
        print("Сертификат уже выдан.")
        print(f"Дата выдачи: {result['created_at']}")

    else:
        print("Сертификат может быть выдан.")

else:
    print("Сертификат не может быть выдан.")

print(f"Причина: {result['reason']}")