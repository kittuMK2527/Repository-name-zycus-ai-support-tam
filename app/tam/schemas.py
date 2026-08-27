"""Pydantic schemas for TAM account health summarization."""
from typing import Optional
from pydantic import BaseModel, Field


class RiskItem(BaseModel):
    """A detected risk or flagged issue."""
    ticket_id: str = Field(description="Related ticket ID")
    risk_type: str = Field(description="Type of risk: churn, escalation, recurring, performance, data_loss")
    reason: str = Field(description="Why this is flagged as a risk")
    evidence_quote: str = Field(description="Direct quote from the ticket")


class AccountHealthResult(BaseModel):
    """Structured output for account health analysis."""
    account_id: str
    company: str
    executive_summary: str = Field(description="3-5 sentence executive summary for QBR preparation")
    open_risks: list[RiskItem] = Field(default_factory=list, description="Identified risks and flagged issues")
    recommended_talking_points: list[str] = Field(default_factory=list, description="TAM discussion points")
    metrics: dict = Field(default_factory=dict, description="Key account metrics")


class AccountHealthRequest(BaseModel):
    """Request model for account health analysis."""
    account_id: str = Field(description="Account ID to analyze")
