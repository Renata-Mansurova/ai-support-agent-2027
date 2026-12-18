import json
import os
import urllib.request

from dotenv import load_dotenv

load_dotenv()

URL = "http://77.50.203.6/v1/chat/completions"
MODEL = "qwen3.6-27b"

def chat_completion(messages, tools=None):

    token = os.getenv("API_TOKEN")

    if not token:
        raise ValueError("API_TOKEN is not set in the environment variables. Please set it in the .env file.")

    body = {
        "model": MODEL,
        "messages": messages,
        "stream": False
    }

    if tools:
        body["tools"] = tools
        body["tool_choice"] = "auto"

    request = urllib.request.Request(
        URL,
        json.dumps(body).encode("utf-8"),
        {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
    )

    with urllib.request.urlopen(request, timeout=90) as response:
        result = json.loads(response.read().decode("utf-8"))
    
    return result["choices"][0]["message"]