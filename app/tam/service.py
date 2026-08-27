"""TAM account health service."""
import logging
from datetime import datetime, timedelta, timezone

from app.tam.schemas import AccountHealthResult, AccountHealthRequest, RiskItem
from app.tam.summarizer import detect_risks
from app.data.loaders import load_tickets, load_accounts, get_account_tickets, build_account_map
from app.retrieval.loader import load_kb_documents, chunk_documents
from app.retrieval.retriever import KBRetriever
from app.llm.client import get_llm_client
from app.config import PROMPTS_DIR

logger = logging.getLogger(__name__)

_retriever: KBRetriever | None = None


def _get_retriever() -> KBRetriever:
    global _retriever
    if _retriever is None:
        docs = load_kb_documents()
        chunks = chunk_documents(docs)
        _retriever = KBRetriever(chunks)
    return _retriever


def _load_prompt(name: str) -> str:
    prompt_file = PROMPTS_DIR / name
    if prompt_file.exists():
        return prompt_file.read_text(encoding="utf-8")
    return ""


def get_account_health(account_id: str) -> AccountHealthResult:
    """Generate account health analysis for a given account.

    Args:
        account_id: The account ID to analyze.

    Returns:
        Structured account health result.

    Raises:
        ValueError: If account not found.
    """
    # Step 1: Find the account
    account_map = build_account_map()
    account = account_map.get(account_id)

    if account is None:
        raise ValueError(f"Account not found: {account_id}")

    # Step 2: Get tickets in last 90 days
    tickets = load_tickets()
    recent_tickets = get_account_tickets(account_id, tickets, days=90)

    # Step 3: Get all tickets for this account (for context)
    all_account_tickets = [t for t in tickets if t["account_id"] == account_id]

    # Step 4: Detect risks
    risks = detect_risks(account, recent_tickets)

    # Step 5: Calculate metrics
    metrics = _calculate_metrics(account, recent_tickets, all_account_tickets)

    # Step 6: Generate talking points (rule-based)
    talking_points = _generate_talking_points(account, recent_tickets, risks)

    # Step 7: Use LLM for executive summary
    llm = get_llm_client()
    system_prompt = _load_prompt("tam_summary_v1.txt")
    if not system_prompt:
        system_prompt = _default_tam_system_prompt()

    user_prompt = _build_tam_user_prompt(account, recent_tickets, risks, metrics)

    try:
        llm_response = llm.generate_json(system_prompt, user_prompt)
    except Exception as e:
        logger.error("LLM call failed during TAM analysis: %s", e)
        llm_response = {}

    executive_summary = llm_response.get("executive_summary", _build_fallback_summary(account, recent_tickets, risks))
    llm_talking_points = llm_response.get("recommended_talking_points", [])

    if llm_talking_points:
        talking_points = llm_talking_points

    return AccountHealthResult(
        account_id=account_id,
        company=account.get("company", "Unknown"),
        executive_summary=executive_summary,
        open_risks=risks,
        recommended_talking_points=talking_points,
        metrics=metrics,
    )


def _calculate_metrics(account: dict, recent_tickets: list[dict], all_tickets: list[dict]) -> dict:
    """Calculate key account metrics."""
    open_tickets = [t for t in recent_tickets if t["status"] in ("Open", "In Progress")]
    p1_tickets = [t for t in recent_tickets if t["urgency"] == "P1"]
    p2_tickets = [t for t in recent_tickets if t["urgency"] == "P2"]

    # Category breakdown
    categories = {}
    for t in recent_tickets:
        cat = t.get("category", "Unknown")
        categories[cat] = categories.get(cat, 0) + 1

    return {
        "total_tickets_90d": len(recent_tickets),
        "open_tickets": len(open_tickets),
        "p1_tickets_90d": len(p1_tickets),
        "p2_tickets_90d": len(p2_tickets),
        "resolved_tickets": len([t for t in recent_tickets if t["status"] in ("Resolved", "Closed")]),
        "category_breakdown": categories,
        "arr_usd": account.get("arr_usd", 0),
        "seats_licensed": account.get("seats_licensed", 0),
        "seats_active": account.get("seats_active", 0),
        "health_status": account.get("health_status", "Unknown"),
        "usage_trend": account.get("usage_trend", "Unknown"),
        "nps_score": account.get("nps_score"),
        "renewal_date": account.get("renewal_date", "Unknown"),
        "days_since_last_qbr": _days_since(account.get("last_qbr_date")),
        "risk_count": 0,  # Will be updated
    }


def _days_since(date_str=None):
    """Calculate days since a date string."""
    if not date_str:
        return None
    try:
        date = datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        return (datetime.now(timezone.utc) - date).days
    except (ValueError, TypeError):
        return None


def _generate_talking_points(account: dict, tickets: list[dict], risks: list[RiskItem]) -> list[str]:
    """Generate rule-based talking points."""
    points = []

    # Health status
    health = account.get("health_status", "Unknown")
    if health in ("At Risk", "Churning"):
        points.append(f"Discuss account health concerns - current status: {health}")
    elif health == "Healthy":
        points.append("Account is healthy - reinforce value and explore expansion opportunities")

    # Usage trend
    usage = account.get("usage_trend", "Unknown")
    if usage == "Declining":
        active = account.get("seats_active", 0)
        licensed = account.get("seats_licensed", 0)
        if licensed > 0:
            utilization = round(active / licensed * 100)
            points.append(f"Address declining usage - currently at {utilization}% seat utilization ({active}/{licensed})")
    elif usage == "Increasing":
        points.append("Positive usage trend - discuss adoption best practices")

    # P1 tickets
    p1_count = account.get("p1_tickets_last_30d", 0)
    if p1_count > 0:
        points.append(f"Review {p1_count} P1 incidents in the last 30 days and discuss root causes")

    # Risks
    churn_risks = [r for r in risks if r.risk_type == "churn"]
    if churn_risks:
        points.append(f"Address {len(churn_risks)} churn risk signals - discuss retention strategy")

    escalation_risks = [r for r in risks if r.risk_type == "escalation"]
    if escalation_risks:
        points.append(f"Review {len(escalation_risks)} escalation signals and discuss resolution plan")

    # Renewal
    renewal = account.get("renewal_date")
    if renewal:
        try:
            renewal_date = datetime.strptime(renewal, "%Y-%m-%d").replace(tzinfo=timezone.utc)
            days_to_renewal = (renewal_date - datetime.now(timezone.utc)).days
            if days_to_renewal < 90:
                points.append(f"Contract renewal in {days_to_renewal} days - discuss renewal terms and expansion")
            elif days_to_renewal < 180:
                points.append(f"Contract renewal in {days_to_renewal} days - begin renewal preparation")
        except (ValueError, TypeError):
            pass

    # NPS
    nps = account.get("nps_score")
    if nps is not None and nps <= 4:
        points.append(f"NPS score of {nps} is critically low - discuss satisfaction improvement plan")

    # Default points if none generated
    if not points:
        points.append("Review overall account satisfaction and product adoption")
        points.append("Discuss any upcoming feature needs or integration requirements")

    return points


def _build_tam_user_prompt(account: dict, tickets: list[dict], risks: list[RiskItem], metrics: dict) -> str:
    """Build user prompt for LLM TAM analysis."""
    ticket_summary = ""
    for t in tickets[:15]:
        ticket_summary += (
            f"- [{t['ticket_id']}] {t['urgency']} | {t['status']} | {t['category']} | "
            f"{t.get('product', 'N/A')}: {t.get('subject', 'N/A')}\n"
        )

    risk_summary = ""
    for r in risks[:10]:
        risk_summary += f"- [{r.ticket_id}] {r.risk_type}: {r.reason}\n  Evidence: {r.evidence_quote}\n"

    return f"""Generate an account health brief for QBR preparation.

Account:
- Company: {account.get('company', 'N/A')}
- TAM: {account.get('tam', 'N/A')}
- Plan: {account.get('plan_tier', 'N/A')}
- ARR: ${account.get('arr_usd', 0):,}
- Health: {account.get('health_status', 'N/A')}
- Usage Trend: {account.get('usage_trend', 'N/A')}
- NPS: {account.get('nps_score', 'N/A')}
- Renewal: {account.get('renewal_date', 'N/A')}
- Customer Since: {account.get('customer_since', 'N/A')}
- Primary Contact: {account.get('primary_contact', {}).get('name', 'N/A')} ({account.get('primary_contact', {}).get('title', 'N/A')})
- Products: {', '.join(account.get('products', []))}

Metrics (last 90 days):
- Total tickets: {metrics.get('total_tickets_90d', 0)}
- Open tickets: {metrics.get('open_tickets', 0)}
- P1 tickets: {metrics.get('p1_tickets_90d', 0)}
- Resolved: {metrics.get('resolved_tickets', 0)}

Recent Tickets:
{ticket_summary}

Detected Risks:
{risk_summary}

Provide:
1. executive_summary: 3-5 sentences for QBR preparation
2. recommended_talking_points: 3-5 practical discussion points
"""


def _build_fallback_summary(account: dict, tickets: list[dict], risks: list[RiskItem]) -> str:
    """Build fallback executive summary."""
    company = account.get("company", "the customer")
    health = account.get("health_status", "Unknown")
    usage = account.get("usage_trend", "Unknown")
    nps = account.get("nps_score")
    p1_count = account.get("p1_tickets_last_30d", 0)

    parts = [
        f"{company} is currently in '{health}' health with '{usage}' usage trend.",
    ]

    if p1_count > 0:
        parts.append(f"There have been {p1_count} P1 incidents in the last 30 days that require attention.")

    churn_risks = [r for r in risks if r.risk_type == "churn"]
    if churn_risks:
        parts.append(f"There are {len(churn_risks)} churn risk signals that need to be addressed proactively.")

    if nps is not None:
        if nps <= 4:
            parts.append(f"The NPS score of {nps} indicates significant customer dissatisfaction.")
        elif nps >= 8:
            parts.append(f"The NPS score of {nps} indicates strong customer satisfaction.")

    parts.append("Recommend discussing key pain points and renewal strategy during the QBR.")

    return " ".join(parts)
