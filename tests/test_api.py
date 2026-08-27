"""Tests for FastAPI endpoints."""
import pytest
from fastapi.testclient import TestClient

from app.api.routes import app


@pytest.fixture
def client():
    return TestClient(app)


class TestHealthEndpoint:
    """Tests for health check endpoint."""

    def test_health_check(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"


class TestTriageEndpoint:
    """Tests for triage endpoint."""

    def test_triage_valid_ticket(self, client):
        response = client.post(
            "/api/v1/triage",
            json={
                "subject": "Test issue",
                "body": "This is a test support ticket about a minor issue.",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert "urgency" in data
        assert data["urgency"] in ("P1", "P2", "P3", "P4")

    def test_triage_missing_fields(self, client):
        response = client.post(
            "/api/v1/triage",
            json={"subject": "Test"},
        )
        assert response.status_code == 422  # Validation error

    def test_triage_empty_body(self, client):
        response = client.post(
            "/api/v1/triage",
            json={"subject": "Test", "body": ""},
        )
        assert response.status_code == 200


class TestAccountHealthEndpoint:
    """Tests for account health endpoint."""

    def test_account_health_valid(self, client):
        response = client.post(
            "/api/v1/account-health",
            json={"account_id": "ACC-3336"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["account_id"] == "ACC-3336"
        assert "executive_summary" in data

    def test_account_health_not_found(self, client):
        response = client.post(
            "/api/v1/account-health",
            json={"account_id": "ACC-99999"},
        )
        assert response.status_code == 404

    def test_account_health_missing_id(self, client):
        response = client.post(
            "/api/v1/account-health",
            json={},
        )
        assert response.status_code == 422
