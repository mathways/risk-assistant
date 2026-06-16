from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class RiskLevel(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class TransactionRequest(BaseModel):
    amount: float = Field(..., gt=0, description="Transaction amount")
    currency: str = Field(default="EUR", min_length=3, max_length=3)
    country: str = Field(default="IT", min_length=2, max_length=2)
    merchant_category: str = Field(default="general", min_length=2, max_length=64)
    hour: int = Field(..., ge=0, le=23)
    user_age_days: int = Field(..., ge=0)
    avg_transaction_amount: float = Field(..., gt=0)
    previous_declines_24h: int = Field(default=0, ge=0)
    transactions_last_hour: int = Field(default=1, ge=0)
    is_international: bool = False
    device_trust_score: float = Field(default=1.0, ge=0, le=1)
    include_ai_explanation: bool = False


class RiskResponse(BaseModel):
    risk_score: float = Field(..., ge=0, le=1)
    risk_level: RiskLevel
    model_score: float = Field(..., ge=0, le=1)
    rule_score: float = Field(..., ge=0, le=1)
    triggered_rules: List[str]
    recommendation: str
    explanation: Optional[str] = None


class PolicyQuestion(BaseModel):
    question: str = Field(..., min_length=5, max_length=500)


class PolicyAnswer(BaseModel):
    question: str
    answer: str
    retrieval_mode: str
    sources: List[str]
