import os

from app.schemas import TransactionRequest

SYSTEM_MESSAGE = """You are a risk analyst assistant for a FinTech engineering demo.
Explain risk decisions clearly and briefly. Do not claim that a transaction is fraudulent.
Use cautious language such as 'may require review' or 'risk indicators'.
"""


def deterministic_explanation(
    transaction: TransactionRequest,
    risk_score: float,
    triggered_rules: list[str],
) -> str:
    if not triggered_rules:
        return "No major risk indicators were triggered by the local rules."

    rules = "; ".join(triggered_rules[:5])
    return (
        f"Risk score is {risk_score:.2f}. Main indicators: {rules}. "
        "The transaction should be handled according to the configured risk level."
    )


def openai_explanation(
    transaction: TransactionRequest,
    risk_score: float,
    triggered_rules: list[str],
) -> str | None:
    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL")
    if not api_key or not model:
        return None

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        response = client.responses.create(
            model=model,
            input=[
                {"role": "system", "content": SYSTEM_MESSAGE},
                {
                    "role": "user",
                    "content": (
                        "Explain this transaction risk decision in 3 concise sentences.\n"
                        f"Risk score: {risk_score:.2f}\n"
                        f"Amount: {transaction.amount} {transaction.currency}\n"
                        f"Country: {transaction.country}\n"
                        f"Merchant category: {transaction.merchant_category}\n"
                        f"Triggered rules: {triggered_rules}"
                    ),
                },
            ],
        )
        return response.output_text
    except Exception:
        return None
