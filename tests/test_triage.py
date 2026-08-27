"""Tests for ticket triage functionality."""
import pytest
from app.triage.classifier import extract_urgency_factors, classify_urgency, determine_responder_team
from app.triage.schemas import TriageResult, TriageRequest, UrgencyFactors


class TestUrgencyClassifier:
    """Tests for urgency classification."""

    def test_production_outage_is_p1(self):
        ticket = {
            "subject": "Production outage - all services down",
            "body": "Our production environment is completely down. All users affected.",
        }
        factors = extract_urgency_factors(ticket)
        urgency = classify_urgency(factors)
        assert urgency == "P1"
        assert factors.production_outage is True

    def test_many_users_affected(self):
        ticket = {
            "subject": "Service degraded",
            "body": "Our service is degraded. Approximately 75 users are affected.",
        }
        factors = extract_urgency_factors(ticket)
        urgency = classify_urgency(factors)
        assert urgency in ("P2", "P3")
        assert factors.affected_users == 75

    def test_minor_issue_is_p4(self):
        ticket = {
            "subject": "Minor UI cosmetic issue",
            "body": "The button color looks slightly off on the dashboard. Minor inconvenience.",
        }
        factors = extract_urgency_factors(ticket)
        urgency = classify_urgency(factors)
        assert urgency == "P4"

    def test_security_issue(self):
        ticket = {
            "subject": "Security vulnerability detected",
            "body": "We've detected an unauthorized access attempt. This is critical.",
        }
        factors = extract_urgency_factors(ticket)
        assert factors.security_issue is True

    def test_escalation_signals(self):
        ticket = {
            "subject": "Escalation from VP",
            "body": "Our VP is frustrated with the ongoing issues. This needs immediate attention.",
        }
        factors = extract_urgency_factors(ticket)
        assert factors.customer_escalation is True


class TestResponderTeam:
    """Tests for responder team determination."""

    def test_billing_goes_to_billing_team(self):
        ticket = {"category": "Billing", "body": "Invoice question"}
        team = determine_responder_team(ticket, "P3")
        assert "Billing" in team

    def test_p1_goes_to_tier2(self):
        ticket = {"category": "Bug", "body": "Production issue"}
        team = determine_responder_team(ticket, "P1")
        assert "Tier-2" in team

    def test_feature_request_to_product(self):
        ticket = {"category": "Feature Request", "body": "Please add dark mode"}
        team = determine_responder_team(ticket, "P4")
        assert "Product" in team


class TestTriageSchema:
    """Tests for triage result schema."""

    def test_triage_result_valid(self):
        result = TriageResult(
            product_area="Connectors",
            issue_category="Bug",
            urgency="P2",
            reasoning="Connection timeout affecting multiple users.",
            known_issue=True,
            knowledge_base_matches=[],
            recommended_responder_team="Tier-2 Engineering",
            draft_first_response="Thank you for reporting this issue.",
        )
        assert result.urgency == "P2"
        assert result.known_issue is True

    def test_triage_request_valid(self):
        request = TriageRequest(
            subject="Test issue",
            body="This is a test issue body.",
        )
        assert request.subject == "Test issue"

    def test_urgency_factors_defaults(self):
        factors = UrgencyFactors()
        assert factors.production_outage is False
        assert factors.affected_users == 0
        assert factors.workaround_available is True
