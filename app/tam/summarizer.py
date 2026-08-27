"""Risk detection logic for TAM account health analysis."""
import logging
import re
from typing import Optional

from app.tam.schemas import RiskItem

logger = logging.getLogger(__name__)

# Risk detection patterns
_CHURN_PATTERNS = [
    r"considering.*competitor", r"considering.*vendor", r"evaluating.*alternative",
    r"churn", r"cancellation", r"cancel.*subscription", r"switch.*provider",
    r"migrat", r"looking.*elsewhere",
]

_ESCALATION_PATTERNS = [
    r"escalat", r"executive", r"vp\s+of", r"director\s+of",
    r"frustrated", r"unacceptable", r"very\s+unhappy",
    r"severe.*impact", r"critical.*issue",
]

_RECURRING_PATTERNS = [
    r"same\s+issue", r"again", r"recurring", r"persistent",
    r"keeps?\s+happening", r"multiple\s+times", r"ongoing",
]

_DATA_LOSS_PATTERNS = [
    r"data\s+loss", r"data\s+corrupt", r"missing\s+data",
    r"inaccessible", r"lost\s+data", r"data\s+disappeared",
]

_PERFORMANCE_PATTERNS = [
    r"slow", r"timeout", r"latency", r"degraded\s+performance",
    r"unusually\s+slow", r"taking\s+too\s+long",
]


def detect_risks(account: dict, tickets: list[dict]) -> list[RiskItem]:
    """Detect risks from account info and ticket history."""
    risks = []

    # Check account-level escalation notes
    escalation_notes = account.get("escalation_notes", [])
    for note in escalation_notes:
        if _matches_patterns(note, _CHURN_PATTERNS):
            risks.append(RiskItem(
                ticket_id="ACCOUNT-LEVEL",
                risk_type="churn",
                reason=f"Escalation note indicates churn risk: {note}",
                evidence_quote=note,
            ))
        elif _matches_patterns(note, _ESCALATION_PATTERNS):
            risks.append(RiskItem(
                ticket_id="ACCOUNT-LEVEL",
                risk_type="escalation",
                reason=f"Escalation note signals escalation: {note}",
                evidence_quote=note,
            ))

    # Check account health signals
    if account.get("health_status") == "Churning":
        risks.append(RiskItem(
            ticket_id="ACCOUNT-LEVEL",
            risk_type="churn",
            reason="Account health status is 'Churning' - explicit churn signal",
            evidence_quote=f"Health status: {account.get('health_status')}",
        ))
    elif account.get("health_status") == "At Risk":
        risks.append(RiskItem(
            ticket_id="ACCOUNT-LEVEL",
            risk_type="churn",
            reason="Account health status is 'At Risk' with declining usage",
            evidence_quote=f"Health status: {account.get('health_status')}, Usage trend: {account.get('usage_trend')}",
        ))

    if account.get("usage_trend") == "Declining":
        risks.append(RiskItem(
            ticket_id="ACCOUNT-LEVEL",
            risk_type="churn",
            reason="Usage trend is declining, indicating potential disengagement",
            evidence_quote=f"Usage trend: {account.get('usage_trend')}, Active seats: {account.get('seats_active')}/{account.get('seats_licensed')}",
        ))

    if account.get("nps_score") is not None and account["nps_score"] <= 4:
        risks.append(RiskItem(
            ticket_id="ACCOUNT-LEVEL",
            risk_type="churn",
            reason=f"NPS score of {account['nps_score']} indicates significant dissatisfaction",
            evidence_quote=f"NPS score: {account['nps_score']}",
        ))

    # Check for P1 tickets in last 30 days
    p1_count = account.get("p1_tickets_last_30d", 0)
    if p1_count >= 3:
        risks.append(RiskItem(
            ticket_id="ACCOUNT-LEVEL",
            risk_type="escalation",
            reason=f"{p1_count} P1 tickets in the last 30 days indicates severe recurring issues",
            evidence_quote=f"P1 tickets last 30 days: {p1_count}",
        ))

    # Check individual tickets for risk signals
    for ticket in tickets:
        ticket_text = f"{ticket.get('subject', '')} {ticket.get('body', '')}"
        ticket_id = ticket.get("ticket_id", "UNKNOWN")

        # Churn risk from ticket content
        if _matches_patterns(ticket_text, _CHURN_PATTERNS):
            quote = _extract_evidence_quote(ticket_text, _CHURN_PATTERNS)
            risks.append(RiskItem(
                ticket_id=ticket_id,
                risk_type="churn",
                reason="Ticket contains churn/competitor language",
                evidence_quote=quote,
            ))

        # Escalation risk
        if _matches_patterns(ticket_text, _ESCALATION_PATTERNS):
            quote = _extract_evidence_quote(ticket_text, _ESCALATION_PATTERNS)
            risks.append(RiskItem(
                ticket_id=ticket_id,
                risk_type="escalation",
                reason="Ticket contains escalation language or executive involvement",
                evidence_quote=quote,
            ))

        # Data loss
        if _matches_patterns(ticket_text, _DATA_LOSS_PATTERNS):
            quote = _extract_evidence_quote(ticket_text, _DATA_LOSS_PATTERNS)
            risks.append(RiskItem(
                ticket_id=ticket_id,
                risk_type="data_loss",
                reason="Ticket indicates data loss or corruption",
                evidence_quote=quote,
            ))

        # Recurring issue (only for open/in-progress tickets)
        if ticket.get("status") in ("Open", "In Progress") and _matches_patterns(ticket_text, _RECURRING_PATTERNS):
            quote = _extract_evidence_quote(ticket_text, _RECURRING_PATTERNS)
            risks.append(RiskItem(
                ticket_id=ticket_id,
                risk_type="recurring",
                reason="Ticket indicates a recurring or persistent issue",
                evidence_quote=quote,
            ))

    # Deduplicate risks
    seen = set()
    unique_risks = []
    for risk in risks:
        key = (risk.ticket_id, risk.risk_type, risk.evidence_quote[:50])
        if key not in seen:
            seen.add(key)
            unique_risks.append(risk)

    return unique_risks


def _matches_patterns(text: str, patterns: list[str]) -> bool:
    """Check if text matches any of the given patterns."""
    text_lower = text.lower()
    return any(re.search(p, text_lower) for p in patterns)


def _extract_evidence_quote(text: str, patterns: list[str]) -> str:
    """Extract the most relevant sentence as evidence quote."""
    sentences = re.split(r"[.!?\n]", text)
    text_lower = text.lower()

    best_sentence = ""
    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue
        for pattern in patterns:
            if re.search(pattern, sentence.lower()):
                if len(sentence) > len(best_sentence):
                    best_sentence = sentence

    if best_sentence:
        return best_sentence[:200]

    # Fallback: return first meaningful sentence
    for sentence in sentences:
        sentence = sentence.strip()
        if len(sentence) > 20:
            return sentence[:200]

    return text[:200]
