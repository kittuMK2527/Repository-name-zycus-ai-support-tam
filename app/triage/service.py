"""Ticket triage service - orchestrates retrieval, classification, and LLM generation."""
import logging
import re
from pathlib import Path

from app.triage.schemas import TriageResult, KBReference, TriageRequest
from app.triage.classifier import extract_urgency_factors, classify_urgency, determine_responder_team
from app.retrieval.loader import load_kb_documents, chunk_documents
from app.retrieval.retriever import KBRetriever
from app.llm.client import get_llm_client
from app.config import PROMPTS_DIR, TRIAGE_PROMPT_VERSION

logger = logging.getLogger(__name__)

_retriever: KBRetriever | None = None


def _get_retriever() -> KBRetriever:
    """Lazy-initialize the KB retriever."""
    global _retriever
    if _retriever is None:
        docs = load_kb_documents()
        chunks = chunk_documents(docs)
        _retriever = KBRetriever(chunks)
    return _retriever


def _load_prompt(name: str) -> str:
    """Load a prompt template from the prompts directory."""
    prompt_file = PROMPTS_DIR / name
    if prompt_file.exists():
        return prompt_file.read_text(encoding="utf-8")
    logger.warning("Prompt file not found: %s", prompt_file)
    return ""


def triage_ticket(ticket: dict | TriageRequest) -> TriageResult:
    """Triage a support ticket.

    Args:
        ticket: Either a dict with subject/body or a TriageRequest.

    Returns:
        Structured triage result.
    """
    if isinstance(ticket, TriageRequest):
        ticket_dict = ticket.model_dump()
    else:
        ticket_dict = ticket

    subject = ticket_dict.get("subject", "")
    body = ticket_dict.get("body", "")
    product = ticket_dict.get("product", "")
    product_area = ticket_dict.get("product_area", "")

    # Step 1: Retrieve relevant KB chunks
    retriever = _get_retriever()
    kb_results = retriever.retrieve_for_ticket(ticket_dict, top_k=5)

    # Step 2: Rule-based urgency classification
    factors = extract_urgency_factors(ticket_dict)
    urgency = classify_urgency(factors)

    # Step 3: Determine responder team
    responder_team = determine_responder_team(ticket_dict, urgency)

    # Step 4: Check for known issues
    known_issue = _check_known_issue(ticket_dict, kb_results)

    # Step 5: Build KB references
    kb_references = []
    for result in kb_results:
        kb_references.append(KBReference(
            document=result["document"],
            relevance=f"Relevant to {product_area or product} - score: {result['relevance_score']}",
            evidence=result["content"][:300],
        ))

    # Step 6: Use LLM for reasoning and response generation
    llm = get_llm_client()
    system_prompt = _load_prompt("triage_v1.txt")
    if not system_prompt:
        system_prompt = _default_triage_system_prompt()

    user_prompt = _build_triage_user_prompt(ticket_dict, kb_results, urgency, responder_team, known_issue)

    try:
        llm_response = llm.generate_json(system_prompt, user_prompt)
    except Exception as e:
        logger.error("LLM call failed during triage: %s", e)
        llm_response = {}

    # Step 7: Build final result
    reasoning = llm_response.get("reasoning", _build_fallback_reasoning(ticket_dict, urgency, factors, known_issue))
    product_area_final = llm_response.get("product_area", product_area or product or "Unknown")
    issue_category = llm_response.get("issue_category", ticket_dict.get("category", "Unknown"))
    draft_response = llm_response.get("draft_first_response", _build_fallback_response(ticket_dict))

    return TriageResult(
        product_area=product_area_final,
        issue_category=issue_category,
        urgency=urgency,
        reasoning=reasoning,
        known_issue=known_issue,
        knowledge_base_matches=kb_references,
        recommended_responder_team=responder_team,
        draft_first_response=draft_response,
    )


def _check_known_issue(ticket: dict, kb_results: list[dict]) -> bool:
    """Check if the ticket matches a known issue pattern."""
    ticket_text = f"{ticket.get('subject', '')} {ticket.get('body', '')}".lower()

    known_patterns = [
        (r"err_connection_timeout", "Known timeout issue"),
        (r"schema_mismatch", "Known schema mismatch"),
        (r"rate_limit_exceeded", "Known rate limiting"),
        (r"auth_token_expired", "Known token expiry"),
        (r"saml_assertion_expired", "Known SAML clock skew"),
        (r"checksum_mismatch", "Known checksum issue"),
        (r"quota_exceeded", "Known quota issue"),
        (r"dependency_unavailable", "Known dependency issue"),
        (r"pipeline_stalled", "Known pipeline stall"),
    ]

    for pattern, _ in known_patterns:
        if re.search(pattern, ticket_text):
            return True

    # Also check if high-relevance KB matches exist
    if kb_results and kb_results[0].get("relevance_score", 0) > 0.3:
        return True

    return False


def _build_triage_user_prompt(
    ticket: dict,
    kb_results: list[dict],
    urgency: str,
    responder_team: str,
    known_issue: bool,
) -> str:
    """Build the user prompt for LLM triage."""
    kb_section = ""
    if kb_results:
        kb_section = "\n\nRelevant Knowledge Base Content:\n"
        for i, r in enumerate(kb_results[:3], 1):
            kb_section += f"\n--- KB Match {i} (Document: {r['document']}) ---\n"
            kb_section += r["content"][:400] + "\n"

    return f"""Analyze this support ticket and provide a structured triage assessment.

Ticket:
Subject: {ticket.get('subject', 'N/A')}
Body: {ticket.get('body', 'N/A')}
Product: {ticket.get('product', 'N/A')}
Product Area: {ticket.get('product_area', 'N/A')}
Category (pre-assigned): {ticket.get('category', 'N/A')}
Plan Tier: {ticket.get('plan_tier', 'N/A')}
Status: {ticket.get('status', 'N/A')}
{kb_section}
Rule-based analysis suggests:
- Urgency: {urgency}
- Responder Team: {responder_team}
- Known Issue: {known_issue}

Please provide:
1. product_area: The product area/module
2. issue_category: The issue category
3. urgency: P1/P2/P3/P4
4. reasoning: Concise evidence-based reasoning (2-4 sentences)
5. known_issue: boolean
6. draft_first_response: Professional first-response message to the customer
"""


def _build_fallback_reasoning(ticket: dict, urgency: str, factors, known_issue: bool) -> str:
    """Build fallback reasoning when LLM is unavailable."""
    parts = []
    parts.append(f"This ticket is classified as {urgency} based on rule-based analysis.")

    if factors.production_outage:
        parts.append("The ticket indicates a production outage affecting operations.")
    if factors.business_critical:
        parts.append("Business-critical functionality is reported as impacted.")
    if factors.affected_users > 0:
        parts.append(f"Approximately {factors.affected_users} users are reported as affected.")
    if factors.customer_escalation:
        parts.append("Customer escalation signals are present.")
    if known_issue:
        parts.append("This appears to match a known issue pattern in the knowledge base.")
    if factors.workaround_available:
        parts.append("A workaround may be available.")

    return " ".join(parts)


def _build_fallback_response(ticket: dict) -> str:
    """Build a fallback first response when LLM is unavailable."""
    return (
        f"Thank you for contacting support regarding '{ticket.get('subject', 'your issue')}'. "
        f"We have received your ticket and our team is reviewing it. "
        f"We will provide an update within our service level agreement timeframe. "
        f"If you have additional details to share, please reply to this ticket."
    )

