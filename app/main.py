from dotenv import load_dotenv
from fastapi import FastAPI

from app.schemas import PolicyAnswer, PolicyQuestion, RiskResponse, TransactionRequest
from app.services.llm_explainer import deterministic_explanation, openai_explanation
from app.services.model import predict_model_score
from app.services.policy_assistant import answer_policy_question
from app.services.risk_rules import calculate_rule_score, recommendation_for, risk_level

load_dotenv()

app = FastAPI(
    title="FinTech Risk Assistant",
    description="Transaction risk scoring API with ML, explainable rules, and optional LLM explanations.",
    version="1.0.0",
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/transactions/score", response_model=RiskResponse)
def score_transaction(transaction: TransactionRequest) -> RiskResponse:
    rule_score, triggered_rules = calculate_rule_score(transaction)
    model_score = predict_model_score(transaction)
    final_score = round((0.55 * rule_score) + (0.45 * model_score), 4)

    explanation = deterministic_explanation(transaction, final_score, triggered_rules)
    if transaction.include_ai_explanation:
        explanation = openai_explanation(transaction, final_score, triggered_rules) or explanation

    return RiskResponse(
        risk_score=final_score,
        risk_level=risk_level(final_score),
        model_score=round(model_score, 4),
        rule_score=round(rule_score, 4),
        triggered_rules=triggered_rules,
        recommendation=recommendation_for(final_score),
        explanation=explanation,
    )


@app.post("/policy/query", response_model=PolicyAnswer)
def query_policy(payload: PolicyQuestion) -> PolicyAnswer:
    answer, retrieval_mode, sources = answer_policy_question(payload.question)
    return PolicyAnswer(
        question=payload.question,
        answer=answer,
        retrieval_mode=retrieval_mode,
        sources=sources,
    )
