"""Rule-based urgency classifier with evidence extraction."""
import re
from typing import Optional

from app.triage.schemas import UrgencyFactors


# Keyword patterns for urgency detection
_OUTAGE_PATTERNS = [
    r"production\s+outage", r"service\s+down", r"system\s+down",
    r"complete\s+failure", r"not\s+working.*all\s+users",
    r"all\s+users.*affected", r"entire\s+team", r"business\s+stopped",
    r"cannot\s+access", r"blocked\s+from\s+accessing",
]

_BUSINESS_CRITICAL_PATTERNS = [
    r"critical", r"urgent", r"asap", r"immediately",
    r"revenue\s+impact", r"data\s+loss", r"data\s+corruption",
    r"security\s+breach", r"unauthorized\s+access",
]

_SECURITY_PATTERNS = [
    r"security", r"breach", r"unauthorized", r"compromised",
    r"vulnerability", r"hack", r"injection",
]

_ESCALATION_PATTERNS = [
    r"escalat", r"executive", r"vp\s+of", r"director\s+of",
    r"frustrated", r"unacceptable", r"considering.*competitor",
    r"considering.*vendor", r"churn",
]

_WORKAROUND_PATTERNS = [
    r"workaround", r"temporary\s+fix", r"can\s+work\s+around",
    r"not\s+blocking", r"minor\s+inconvenience",
]

_HIGH_SEVERITY_PATTERNS = [
    r"critical", r"severe", r"complete\s+failure",
    r"no\s+workaround", r"blocking\s+all",
]

_MODERATE_SEVERITY_PATTERNS = [
    r"moderate", r"significant", r"important",
    r"affecting\s+\d+\s+users", r"degraded",
]


def extract_urgency_factors(ticket: dict) -> UrgencyFactors:
    """Extract urgency factors from ticket text using rule-based analysis."""
    text = f"{ticket.get('subject', '')} {ticket.get('body', '')}".lower()

    # Check for production outage
    production_outage = any(re.search(p, text) for p in _OUTAGE_PATTERNS)

    # Check for business critical language
    business_critical = any(re.search(p, text) for p in _BUSINESS_CRITICAL_PATTERNS)

    # Extract affected user count
    affected_users = 0
    user_match = re.search(r"(\d+)\s*(?:users?|people|employees|team\s+members)", text)
    if user_match:
        affected_users = int(user_match.group(1))

    # Check for security issues
    security_issue = any(re.search(p, text) for p in _SECURITY_PATTERNS)

    # Check for escalation signals
    customer_escalation = any(re.search(p, text) for p in _ESCALATION_PATTERNS)

    # Check for workaround availability
    workaround_available = any(re.search(p, text) for p in _WORKAROUND_PATTERNS)

    # Determine severity language
    if any(re.search(p, text) for p in _HIGH_SEVERITY_PATTERNS):
        severity_language = "high"
    elif any(re.search(p, text) for p in _MODERATE_SEVERITY_PATTERNS):
        severity_language = "moderate"
    else:
        severity_language = "low"

    return UrgencyFactors(
        production_outage=production_outage,
        business_critical=business_critical,
        affected_users=affected_users,
        security_issue=security_issue,
        customer_escalation=customer_escalation,
        workaround_available=workaround_available,
        severity_language=severity_language,
    )


def classify_urgency(factors: UrgencyFactors) -> str:
    """Classify urgency based on extracted factors.

    Priority Methodology:
    - P1 (Critical): Production outage, business stopped, or security breach
    - P2 (High): Major impact, significant workaround needed, many users affected
    - P3 (Moderate): Moderate impact, workaround available
    - P4 (Low): Minor issue, cosmetic, or low impact
    """
    # P1 conditions
    if factors.production_outage:
        return "P1"
    if factors.security_issue and factors.business_critical:
        return "P1"
    if factors.affected_users > 100 and factors.business_critical:
        return "P1"

    # P2 conditions
    if factors.business_critical and factors.affected_users > 20:
        return "P2"
    if factors.customer_escalation and factors.severity_language == "high":
        return "P2"
    if factors.affected_users > 50:
        return "P2"
    if factors.severity_language == "high" and not factors.workaround_available:
        return "P2"

    # P3 conditions
    if factors.business_critical:
        return "P3"
    if factors.affected_users > 5:
        return "P3"
    if factors.severity_language == "moderate":
        return "P3"
    if factors.customer_escalation:
        return "P3"

    # P4 default
    return "P4"


def determine_responder_team(ticket: dict, urgency: str) -> str:
    """Determine the recommended responder team."""
    product = ticket.get("product", "").lower()
    category = ticket.get("category", "").lower()

    if category == "billing":
        return "Billing & Finance"
    if category == "onboarding":
        return "Customer Onboarding"
    if category == "feature request":
        return "Product Management"
    if category == "integration":
        return "Integrations Team"

    if urgency in ("P1", "P2"):
        return "Tier-2 Engineering"

    if "security" in f"{ticket.get('subject', '')} {ticket.get('body', '')}".lower():
        return "Security Team"

    return "Tier-1 Support"
