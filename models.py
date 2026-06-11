"""Pydantic v2 models for structured LLM output (assignment requirement 7).

Each node calls `llm.with_structured_output(Model)` so the LLM returns typed,
validated objects instead of free text. Schemas are kept flat and well-described
because Groq implements structured output via tool-calling.
"""
from typing import Literal
from pydantic import BaseModel, Field


class ClassificationOutput(BaseModel):
    """Classification of a customer support request."""

    category: Literal["FAQ", "Billing", "Technical", "Account", "Refund", "Complaint", "Other"] = Field(
        description="The primary category of the support request"
    )
    confidence: float = Field(
        description="Confidence score for the classification, between 0.0 and 1.0",
        ge=0.0,
        le=1.0,
    )
    complexity: Literal["low", "medium", "high"] = Field(
        description="Estimated complexity: low (simple FAQ), medium (needs investigation), high (complex/edge case)"
    )
    sentiment: Literal["positive", "neutral", "frustrated", "angry"] = Field(
        description="Detected customer sentiment from the query"
    )


class SupportResponse(BaseModel):
    """A resolved support response."""

    answer: str = Field(
        description="Clear, helpful answer to the customer's query. Use plain language."
    )
    resolved: bool = Field(
        description="True if the answer fully resolves the customer's issue, False if human follow-up is needed"
    )
    escalation_required: bool = Field(
        description="True if this issue must be escalated to a human agent"
    )
    escalation_reason: str = Field(
        default="",
        description="Reason for escalation. Empty string if escalation_required is False.",
    )


class QualityCheckOutput(BaseModel):
    """Quality evaluation of a support response."""

    is_adequate: bool = Field(
        description="True if the answer is clear, accurate, and complete enough to send to the customer"
    )
    score: int = Field(
        description="Quality score from 0 to 100 (accuracy, clarity, completeness, tone)",
        ge=0,
        le=100,
    )
    improvement_hint: str = Field(
        default="",
        description="Specific actionable hint for improving the answer. Empty if is_adequate is True.",
    )
