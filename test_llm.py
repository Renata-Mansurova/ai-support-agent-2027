
import json
import urllib.request
from dotenv import load_dotenv
import os

load_dotenv()

URL = "http://77.50.203.6/v1/chat/completions"
TOKEN = os.getenv("API_TOKEN")


def stream(prompt, model="qwen3.6-27b"):
    body = {"model": model, "stream": True, "messages": [{"role": "user", "content": prompt}]}
    request = urllib.request.Request(
        URL,
        json.dumps(body).encode(),
        {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request) as response:
        for line in response:
            line = line.decode().strip()
            if not line.startswith("data: ") or line == "data: [DONE]":
                continue
            delta = json.loads(line[6:])["choices"][0]["delta"]
            thinking = delta.get("reasoning") or delta.get("reasoning_content")
            if thinking:
                print(f"\033[90m{thinking}\033[0m", end="", flush=True)
            if delta.get("content"):
                print(delta["content"], end="", flush=True)
    print()


stream("Объясни в двух предложениях, что такое agent loop")