from app.schemas import TransactionRequest

HIGH_RISK_MERCHANTS = {"crypto", "gambling", "electronics", "luxury"}
HIGH_RISK_COUNTRIES = {"RU", "KP", "IR"}


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def calculate_rule_score(transaction: TransactionRequest) -> tuple[float, list[str]]:
    """Return a deterministic risk score and the rules that contributed to it."""
    score = 0.0
    rules: list[str] = []

    amount_ratio = transaction.amount / max(transaction.avg_transaction_amount, 1)
    if amount_ratio >= 10:
        score += 0.25
        rules.append("amount is at least 10x higher than user's average")
    elif amount_ratio >= 5:
        score += 0.15
        rules.append("amount is at least 5x higher than user's average")

    if transaction.previous_declines_24h >= 3:
        score += 0.2
        rules.append("three or more declined transactions in the last 24 hours")
    elif transaction.previous_declines_24h > 0:
        score += 0.08
        rules.append("recent declined transactions detected")

    if transaction.transactions_last_hour >= 6:
        score += 0.18
        rules.append("unusually high transaction frequency in the last hour")
    elif transaction.transactions_last_hour >= 3:
        score += 0.08
        rules.append("increased transaction frequency in the last hour")

    if transaction.is_international:
        score += 0.1
        rules.append("international transaction")

    if transaction.device_trust_score < 0.4:
        score += 0.18
        rules.append("low device trust score")
    elif transaction.device_trust_score < 0.7:
        score += 0.08
        rules.append("medium device trust score")

    if transaction.hour <= 5:
        score += 0.07
        rules.append("night-time transaction")

    if transaction.user_age_days < 14:
        score += 0.1
        rules.append("new customer account")

    if transaction.merchant_category.lower() in HIGH_RISK_MERCHANTS:
        score += 0.08
        rules.append("higher-risk merchant category")

    if transaction.country.upper() in HIGH_RISK_COUNTRIES:
        score += 0.15
        rules.append("country requires additional review")

    return clamp(score), rules


def risk_level(score: float) -> str:
    if score >= 0.7:
        return "high"
    if score >= 0.35:
        return "medium"
    return "low"


def recommendation_for(score: float) -> str:
    level = risk_level(score)
    if level == "high":
        return "Escalate for manual review before approval."
    if level == "medium":
        return "Apply additional verification or step-up authentication."
    return "Approve automatically if no external restrictions are present."
