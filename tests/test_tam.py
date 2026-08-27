"""Tests for TAM account health functionality."""
import pytest
from datetime import datetime, timedelta, timezone

from app.tam.summarizer import detect_risks
from app.tam.schemas import AccountHealthResult, RiskItem


class TestRiskDetection:
    """Tests for risk detection logic."""

    def test_churning_account_detected(self):
        account = {
            "account_id": "ACC-TEST",
            "health_status": "Churning",
            "usage_trend": "Declining",
            "escalation_notes": [],
            "nps_score": 3,
            "p1_tickets_last_30d": 2,
        }
        risks = detect_risks(account, [])
        churn_risks = [r for r in risks if r.risk_type == "churn"]
        assert len(churn_risks) > 0

    def test_escalation_notes_detected(self):
        account = {
            "account_id": "ACC-TEST",
            "health_status": "Healthy",
            "usage_trend": "Stable",
            "escalation_notes": [
                "Decision maker considering competing vendor evaluation"
            ],
            "nps_score": 7,
            "p1_tickets_last_30d": 0,
        }
        risks = detect_risks(account, [])
        assert any(r.risk_type == "churn" for r in risks)

    def test_low_nps_detected(self):
        account = {
            "account_id": "ACC-TEST",
            "health_status": "Healthy",
            "usage_trend": "Stable",
            "escalation_notes": [],
            "nps_score": 3,
            "p1_tickets_last_30d": 0,
        }
        risks = detect_risks(account, [])
        churn_risks = [r for r in risks if r.risk_type == "churn" and "NPS" in r.reason]
        assert len(churn_risks) > 0

    def test_ticket_churn_language_detected(self):
        account = {
            "account_id": "ACC-TEST",
            "health_status": "Healthy",
            "usage_trend": "Stable",
            "escalation_notes": [],
            "nps_score": 7,
            "p1_tickets_last_30d": 0,
        }
        tickets = [
            {
                "ticket_id": "TKT-10001",
                "account_id": "ACC-TEST",
                "subject": "Considering alternative vendor",
                "body": "We are evaluating other vendors due to ongoing issues.",
                "status": "Open",
            }
        ]
        risks = detect_risks(account, tickets)
        assert any(r.risk_type == "churn" for r in risks)

    def test_data_loss_ticket_detected(self):
        account = {
            "account_id": "ACC-TEST",
            "health_status": "Healthy",
            "usage_trend": "Stable",
            "escalation_notes": [],
            "nps_score": 7,
            "p1_tickets_last_30d": 0,
        }
        tickets = [
            {
                "ticket_id": "TKT-10002",
                "account_id": "ACC-TEST",
                "subject": "Data loss incident",
                "body": "We've experienced data corruption in our database.",
                "status": "Open",
            }
        ]
        risks = detect_risks(account, tickets)
        assert any(r.risk_type == "data_loss" for r in risks)

    def test_no_false_positives(self):
        account = {
            "account_id": "ACC-TEST",
            "health_status": "Healthy",
            "usage_trend": "Increasing",
            "escalation_notes": [],
            "nps_score": 9,
            "p1_tickets_last_30d": 0,
        }
        tickets = [
            {
                "ticket_id": "TKT-10003",
                "account_id": "ACC-TEST",
                "subject": "How to configure dashboard",
                "body": "I need help setting up my dashboard. Thank you.",
                "status": "Resolved",
            }
        ]
        risks = detect_risks(account, tickets)
        # Should have minimal or no high-confidence risks
        high_confidence = [r for r in risks if r.risk_type in ("churn", "data_loss")]
        assert len(high_confidence) == 0


class TestAccountHealthSchema:
    """Tests for account health result schema."""

    def test_risk_item_valid(self):
        risk = RiskItem(
            ticket_id="TKT-10001",
            risk_type="churn",
            reason="Customer considering alternatives",
            evidence_quote="We are evaluating other vendors",
        )
        assert risk.ticket_id == "TKT-10001"
        assert risk.risk_type == "churn"

    def test_account_health_result_valid(self):
        result = AccountHealthResult(
            account_id="ACC-3336",
            company="Test Corp",
            executive_summary="Test summary with enough content to be valid.",
            open_risks=[],
            recommended_talking_points=["Point 1", "Point 2"],
            metrics={"total_tickets_90d": 5},
        )
        assert result.account_id == "ACC-3336"
        assert len(result.recommended_talking_points) == 2
