"""Pydantic schemas for ticket triage."""
from typing import Optional
from pydantic import BaseModel, Field


class KBReference(BaseModel):
    """A knowledge base reference."""
    document: str = Field(description="Source document filename")
    relevance: str = Field(description="How this document is relevant")
    evidence: str = Field(description="Key excerpt from the document")


class TriageResult(BaseModel):
    """Structured output from ticket triage."""
    product_area: str = Field(description="Product area/module classification")
    issue_category: str = Field(description="Issue category")
    urgency: str = Field(description="Priority level: P1, P2, P3, or P4")
    reasoning: str = Field(description="Concise reasoning for the classification")
    known_issue: bool = Field(description="Whether this matches a known issue pattern")
    knowledge_base_matches: list[KBReference] = Field(
        default_factory=list,
        description="Relevant KB documents"
    )
    recommended_responder_team: str = Field(description="Team to handle this ticket")
    draft_first_response: str = Field(description="Professional first-response message")


class TriageRequest(BaseModel):
    """Request model for ticket triage."""
    subject: str = Field(description="Ticket subject line")
    body: str = Field(description="Ticket body text")
    ticket_id: Optional[str] = Field(default=None, description="Optional ticket ID for reference")


class UrgencyFactors(BaseModel):
    """Factors used to determine urgency."""
    production_outage: bool = False
    business_critical: bool = False
    affected_users: int = 0
    security_issue: bool = False
    customer_escalation: bool = False
    workaround_available: bool = True
    severity_language: str = "moderate"
