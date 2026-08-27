"""Tests for data loading and validation."""
import json
import pytest
from pathlib import Path
from datetime import datetime, timedelta, timezone

from app.data.loaders import (
    load_tickets, load_accounts, build_account_map,
    get_account_tickets, get_ticket_by_id, get_account_by_id,
)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


class TestTicketLoading:
    """Tests for ticket data loading."""

    def test_load_tickets_returns_list(self):
        tickets = load_tickets(DATA_DIR)
        assert isinstance(tickets, list)

    def test_load_tickets_count(self):
        tickets = load_tickets(DATA_DIR)
        assert len(tickets) == 500

    def test_ticket_has_required_fields(self):
        tickets = load_tickets(DATA_DIR)
        required_fields = [
            "ticket_id", "account_id", "company", "subject", "body",
            "product", "product_area", "category", "urgency", "status",
            "created_at", "updated_at",
        ]
        for ticket in tickets[:10]:
            for field in required_fields:
                assert field in ticket, f"Missing field {field} in ticket {ticket.get('ticket_id')}"

    def test_ticket_urgency_values(self):
        tickets = load_tickets(DATA_DIR)
        valid_urgencies = {"P1", "P2", "P3", "P4"}
        for ticket in tickets:
            assert ticket["urgency"] in valid_urgencies, f"Invalid urgency: {ticket['urgency']}"

    def test_ticket_status_values(self):
        tickets = load_tickets(DATA_DIR)
        valid_statuses = {"Open", "In Progress", "Pending Customer", "Resolved", "Closed"}
        for ticket in tickets:
            assert ticket["status"] in valid_statuses, f"Invalid status: {ticket['status']}"

    def test_get_ticket_by_id(self):
        tickets = load_tickets(DATA_DIR)
        first_ticket = tickets[0]
        found = get_ticket_by_id(first_ticket["ticket_id"], tickets)
        assert found is not None
        assert found["ticket_id"] == first_ticket["ticket_id"]

    def test_get_ticket_by_id_not_found(self):
        tickets = load_tickets(DATA_DIR)
        found = get_ticket_by_id("TKT-99999", tickets)
        assert found is None


class TestAccountLoading:
    """Tests for account data loading."""

    def test_load_accounts_returns_list(self):
        accounts = load_accounts(DATA_DIR)
        assert isinstance(accounts, list)

    def test_load_accounts_count(self):
        accounts = load_accounts(DATA_DIR)
        assert len(accounts) == 50

    def test_account_has_required_fields(self):
        accounts = load_accounts(DATA_DIR)
        required_fields = [
            "account_id", "company", "tam", "plan_tier", "arr_usd",
            "health_status", "usage_trend",
        ]
        for account in accounts[:10]:
            for field in required_fields:
                assert field in account, f"Missing field {field} in account {account.get('account_id')}"

    def test_build_account_map(self):
        account_map = build_account_map(DATA_DIR)
        assert isinstance(account_map, dict)
        assert len(account_map) == 50

    def test_get_account_by_id(self):
        account = get_account_by_id("ACC-3336", DATA_DIR)
        assert account is not None
        assert account["account_id"] == "ACC-3336"

    def test_get_account_by_id_not_found(self):
        account = get_account_by_id("ACC-99999", DATA_DIR)
        assert account is None


class TestAccountTickets:
    """Tests for account-ticket relationship."""

    def test_get_account_tickets(self):
        tickets = load_tickets(DATA_DIR)
        # Get tickets for first account
        first_ticket = tickets[0]
        account_id = first_ticket["account_id"]
        account_tickets = get_account_tickets(account_id, tickets, days=365)
        assert len(account_tickets) > 0
        assert all(t["account_id"] == account_id for t in account_tickets)

    def test_get_account_tickets_90_day_filter(self):
        tickets = load_tickets(DATA_DIR)
        cutoff = datetime.now(timezone.utc) - timedelta(days=90)
        account_tickets = get_account_tickets("ACC-3336", tickets, days=90)
        for ticket in account_tickets:
            created = datetime.fromisoformat(ticket["created_at"].replace("Z", "+00:00"))
            assert created > cutoff

    def test_get_account_tickets_empty(self):
        tickets = load_tickets(DATA_DIR)
        account_tickets = get_account_tickets("ACC-99999", tickets, days=90)
        assert len(account_tickets) == 0
