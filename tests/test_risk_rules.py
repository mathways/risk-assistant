from app.schemas import TransactionRequest
from app.services.risk_rules import calculate_rule_score, risk_level


def test_high_risk_transaction_triggers_rules():
    transaction = TransactionRequest(
        amount=5000,
        avg_transaction_amount=100,
        hour=2,
        user_age_days=3,
        previous_declines_24h=4,
        transactions_last_hour=8,
        is_international=True,
        device_trust_score=0.2,
        merchant_category="electronics",
        country="IT",
    )

    score, rules = calculate_rule_score(transaction)

    assert score > 0.7
    assert risk_level(score) == "high"
    assert len(rules) >= 5


def test_low_risk_transaction_is_low():
    transaction = TransactionRequest(
        amount=30,
        avg_transaction_amount=70,
        hour=14,
        user_age_days=400,
        previous_declines_24h=0,
        transactions_last_hour=1,
        is_international=False,
        device_trust_score=0.95,
        merchant_category="groceries",
        country="IT",
    )

    score, rules = calculate_rule_score(transaction)

    assert score < 0.35
    assert risk_level(score) == "low"
    assert rules == []
