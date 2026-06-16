from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

MODEL_PATH = Path(__file__).resolve().parents[1] / "app" / "models" / "fraud_model.joblib"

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


def build_dataset(rows: int = 5000, seed: int = 42) -> tuple[pd.DataFrame, np.ndarray]:
    rng = np.random.default_rng(seed)

    avg_transaction_amount = rng.lognormal(mean=4.7, sigma=0.65, size=rows)
    amount_ratio = rng.lognormal(mean=0.3, sigma=1.0, size=rows)
    amount = avg_transaction_amount * amount_ratio
    hour = rng.integers(0, 24, size=rows)
    user_age_days = rng.integers(0, 1200, size=rows)
    previous_declines_24h = rng.poisson(0.45, size=rows)
    transactions_last_hour = rng.poisson(1.2, size=rows)
    is_international = rng.binomial(1, 0.18, size=rows)
    device_trust_score = rng.beta(5, 2, size=rows)

    risk_signal = (
        0.32 * (amount_ratio > 6)
        + 0.25 * (previous_declines_24h >= 3)
        + 0.20 * (transactions_last_hour >= 5)
        + 0.16 * (device_trust_score < 0.45)
        + 0.12 * (is_international == 1)
        + 0.10 * (hour <= 5)
        + 0.10 * (user_age_days < 14)
    )

    noise = rng.normal(0, 0.08, size=rows)
    y = ((risk_signal + noise) > 0.32).astype(int)

    data = pd.DataFrame(
        {
            "amount": amount,
            "hour": hour,
            "user_age_days": user_age_days,
            "avg_transaction_amount": avg_transaction_amount,
            "previous_declines_24h": previous_declines_24h,
            "transactions_last_hour": transactions_last_hour,
            "is_international": is_international,
            "device_trust_score": device_trust_score,
            "amount_ratio": amount_ratio,
        },
        columns=FEATURE_COLUMNS,
    )

    return data, y


def train() -> None:
    x, y = build_dataset()

    pipeline = Pipeline(
        steps=[
            ("scaler", StandardScaler()),
            ("classifier", LogisticRegression(max_iter=1000, random_state=42)),
        ]
    )

    pipeline.fit(x, y)

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, MODEL_PATH)

    print(f"Saved model to {MODEL_PATH}")


if __name__ == "__main__":
    train()
