import json
import urllib.request
from dotenv import load_dotenv
import os

load_dotenv()  # Load environment variables from .env file

URL = "http://77.50.203.6/v1/chat/completions"
TOKEN = os.getenv("API_TOKEN")  # Get the token from environment variable
MODEL = "qwen3.6-27b"

if not TOKEN:
    raise ValueError("API_TOKEN is not set in the environment variables. Please set it in the .env file.")

tools = [
    {
        'type': 'function',
        'function': {
            'name': 'lookup_order',
            'description': 'Находит заказ покупателя по номеру и возвращает его статус.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'order_id': {
                        'type': 'string',
                        'description': 'Номер заказа'
                    }
                },
                'required': ['order_id']
            }
        }
    }
]

body = {
    "model": MODEL,
    "messages": [
        {
            "role": "user",
            "content": "Проверь статус заказа №1042. Используй инструмент lookup_order для получения информации о заказе. Не придумывай статус."
        }
    ],
    "tools": tools,
    "tool_choice": "auto",
    "stream": False
}

request = urllib.request.Request(
    URL,
    json.dumps(body).encode("utf-8"),
    {
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json"
    }

)

try:
    with urllib.request.urlopen(request, timeout=90) as response:
        result = json.loads(response.read().decode("utf-8"))

    message = result["choices"][0]["message"]
    finish_reason = result["choices"][0]["finish_reason"]

    print("Finish Reason:", finish_reason)
    print("Message:", message.get("content"))

    tool_calls = message.get("tool_calls", [])

    if tool_calls:
        print("\nМодель запросила вызов инструмента!")

        for call in tool_calls:
            print("Function", call['function']['name'])
            print("Arguments:", call['function']['arguments'])

    else:
        print("\nМодель не вернула вызов инструмента.")

except Exception as e:
    print("Ошибка запроса:", str(e))