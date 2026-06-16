from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_score_transaction():
    payload = {
        "amount": 2400,
        "currency": "EUR",
        "country": "IT",
        "merchant_category": "electronics",
        "hour": 2,
        "user_age_days": 12,
        "avg_transaction_amount": 120,
        "previous_declines_24h": 2,
        "transactions_last_hour": 5,
        "is_international": True,
        "device_trust_score": 0.32,
        "include_ai_explanation": False,
    }
    response = client.post("/transactions/score", json=payload)
    body = response.json()

    assert response.status_code == 200
    assert 0 <= body["risk_score"] <= 1
    assert body["risk_level"] in {"low", "medium", "high"}
    assert body["triggered_rules"]
    assert body["explanation"]


def test_policy_query():
    response = client.post("/policy/query", json={"question": "When should a transaction be escalated?"})
    body = response.json()

    assert response.status_code == 200
    assert body["sources"]
    assert "transaction" in body["answer"].lower()
