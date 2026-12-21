from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_version():
    response = client.get("/version")

    assert response.status_code == 200
    assert response.json()["version"] == "candidate_2"

def test_predict(monkeypatch):
    from app import main

    monkeypatch.setattr(
        main,
        "run_agent_candidate_2",
        lambda message: {"message": "Тестовый ответ"}
    )

    response = client.post(
        "/predict",
        json={"message": "Здравствуйте"}
    )

    assert response.status_code == 200
    assert response.json()["result"]["message"] == "Тестовый ответ"
    assert response.json()["request_id"]
    assert response.json()["latency_ms"] >= 0


def test_predict_empty_message():
    response = client.post(
        "/predict",
        json={"message": ""}
    )

    assert response.status_code == 422
