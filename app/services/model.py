from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd

from app.schemas import TransactionRequest
from app.services.risk_rules import calculate_rule_score

MODEL_PATH = Path(__file__).resolve().parents[1] / "models" / "fraud_model.joblib"
FEATURE_COLUMNS = [
    "amount",
    "hour",
    "user_age_days",
    "avg_transaction_amount",
    "previous_declines_24h",
    "transactions_last_hour",
    "is_international",
    "device_trust_score",
    "amount_ratio",
]


@lru_cache(maxsize=1)
def load_model():
    if MODEL_PATH.exists():
        return joblib.load(MODEL_PATH)
    return None


def transaction_to_features(transaction: TransactionRequest) -> pd.DataFrame:
    amount_ratio = transaction.amount / max(transaction.avg_transaction_amount, 1)
    row = {
        "amount": transaction.amount,
        "hour": transaction.hour,
        "user_age_days": transaction.user_age_days,
        "avg_transaction_amount": transaction.avg_transaction_amount,
        "previous_declines_24h": transaction.previous_declines_24h,
        "transactions_last_hour": transaction.transactions_last_hour,
        "is_international": int(transaction.is_international),
        "device_trust_score": transaction.device_trust_score,
        "amount_ratio": amount_ratio,
    }
    return pd.DataFrame([row], columns=FEATURE_COLUMNS)


def predict_model_score(transaction: TransactionRequest) -> float:
    model = load_model()
    if model is None:
        score, _ = calculate_rule_score(transaction)
        return score

    features = transaction_to_features(transaction)
    probability = model.predict_proba(features)[0][1]
    return float(max(0.0, min(1.0, probability)))
