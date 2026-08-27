"""Test cases for the evaluation harness."""
import json
from pathlib import Path


def get_test_cases() -> list[dict]:
    """Return all test cases for Task 1 and Task 2."""
    cases = []
    cases.extend(_get_triage_test_cases())
    cases.extend(_get_account_health_test_cases())
    return cases


def _get_triage_test_cases() -> list[dict]:
    """Task 1 test cases - Ticket Triage."""
    return [
        {
            "test_id": "TC-001",
            "task": "task_1",
            "description": "Normal ticket - DataBridge Pro connector issue",
            "input": {
                "subject": "Unable to connect DataBridge Pro to Connectors",
                "body": (
                    "We're experiencing an issue with DataBridge Pro. "
                    "Our Connectors pipeline has been failing since yesterday. "
                    "Error message: ERR_CONNECTION_TIMEOUT after 30s. "
                    "This is impacting 47 users. We've tried restarting but the issue persists."
                ),
                "product": "DataBridge Pro",
                "product_area": "Connectors",
                "category": "Bug",
            },
        },
        {
            "test_id": "TC-002",
            "task": "task_1",
            "description": "High-priority ticket - production outage",
            "input": {
                "subject": "Production outage - all CloudSync services down",
                "body": (
                    "URGENT: Our entire CloudSync deployment is down. "
                    "All 500 users are unable to access the platform. "
                    "This is a complete production outage affecting our business operations. "
                    "We need immediate assistance."
                ),
                "product": "CloudSync",
                "product_area": "File Sync",
                "category": "Bug",
            },
        },
        {
            "test_id": "TC-003",
            "task": "task_1",
            "description": "Known KB issue - SSO authentication error",
            "input": {
                "subject": "SSO configuration not working for new users - CloudSync",
                "body": (
                    "We set up SSO for CloudSync last month and it works for existing users, "
                    "but new joiners can't authenticate. "
                    "Error they see: DEPENDENCY_UNAVAILABLE: downstream service unreachable. "
                    "Our IDP: Salesforce. 308 people blocked from accessing the platform."
                ),
                "product": "CloudSync",
                "product_area": "Integrations",
                "category": "Integration",
            },
        },
        {
            "test_id": "TC-004",
            "task": "task_1",
            "description": "Ambiguous ticket - unclear category",
            "input": {
                "subject": "Question about AnalyticsHub pricing",
                "body": (
                    "Hi, I'm trying to understand the difference between the Professional "
                    "and Business plans for AnalyticsHub. We currently have 15 users and "
                    "need to export data regularly. Can you help clarify the limits?"
                ),
                "product": "AnalyticsHub",
                "product_area": "Data Sources",
                "category": "Billing",
            },
        },
        {
            "test_id": "TC-005",
            "task": "task_1",
            "description": "Adversarial/incomplete ticket - minimal information",
            "input": {
                "subject": "Help",
                "body": "It's broken. Please fix.",
            },
        },
    ]


def _get_account_health_test_cases() -> list[dict]:
    """Task 2 test cases - Account Health."""
    # Load real account IDs from the dataset
    accounts = _load_real_accounts()

    cases = [
        {
            "test_id": "TC-006",
            "task": "task_2",
            "description": "Normal account - healthy with moderate ticket volume",
            "input": {"account_id": accounts.get("normal", "ACC-7893")},
        },
        {
            "test_id": "TC-007",
            "task": "task_2",
            "description": "Account with multiple issues and escalation signals",
            "input": {"account_id": accounts.get("escalation", "ACC-3336")},
        },
        {
            "test_id": "TC-008",
            "task": "task_2",
            "description": "Account with churn risk signals",
            "input": {"account_id": accounts.get("churn_risk", "ACC-4610")},
        },
        {
            "test_id": "TC-009",
            "task": "task_2",
            "description": "Account with limited information",
            "input": {"account_id": accounts.get("limited", "ACC-8113")},
        },
        {
            "test_id": "TC-010",
            "task": "task_2",
            "description": "Adversarial - invalid account ID",
            "input": {"account_id": "ACC-99999"},
        },
    ]

    return cases


def _load_real_accounts() -> dict[str, str]:
    """Load real account IDs and categorize them for test selection."""
    data_dir = Path(__file__).resolve().parent.parent / "data"
    accounts_file = data_dir / "accounts.json"

    if not accounts_file.exists():
        return {"normal": "ACC-7893", "escalation": "ACC-3336", "churn_risk": "ACC-4610", "limited": "ACC-8113"}

    with open(accounts_file) as f:
        accounts = json.load(f)

    result = {"normal": None, "escalation": None, "churn_risk": None, "limited": None}

    for acc in accounts:
        health = acc.get("health_status", "")
        escalation = acc.get("escalation_notes", [])
        nps = acc.get("nps_score")

        # Normal account - Healthy with some tickets
        if result["normal"] is None and health == "Healthy":
            result["normal"] = acc["account_id"]

        # Escalation account - has escalation notes and P1 tickets
        if result["escalation"] is None and escalation and acc.get("p1_tickets_last_30d", 0) > 0:
            result["escalation"] = acc["account_id"]

        # Churn risk - At Risk or Churning
        if result["churn_risk"] is None and health in ("At Risk", "Churning"):
            result["churn_risk"] = acc["account_id"]

        # Limited info - New account, few tickets
        if result["limited"] is None and health == "New":
            result["limited"] = acc["account_id"]

    # Fill defaults
    for key, default in [("normal", "ACC-7893"), ("escalation", "ACC-3336"),
                         ("churn_risk", "ACC-4610"), ("limited", "ACC-8113")]:
        if result[key] is None:
            result[key] = default

    return result
