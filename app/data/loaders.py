"""Data loaders for tickets and accounts."""
import json
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

_TICKETS_CACHE: Optional[list[dict]] = None
_ACCOUNTS_CACHE: Optional[list[dict]] = None


def load_tickets(data_dir: Path | None = None) -> list[dict]:
    """Load tickets from JSON file."""
    global _TICKETS_CACHE
    if _TICKETS_CACHE is not None:
        return _TICKETS_CACHE

    from app.config import DATA_DIR
    path = data_dir or DATA_DIR
    file_path = path / "tickets.json"

    if not file_path.exists():
        logger.error("Tickets file not found: %s", file_path)
        return []

    with open(file_path, "r") as f:
        _TICKETS_CACHE = json.load(f)

    logger.info("Loaded %d tickets", len(_TICKETS_CACHE))
    return _TICKETS_CACHE


def load_accounts(data_dir: Path | None = None) -> list[dict]:
    """Load accounts from JSON file."""
    global _ACCOUNTS_CACHE
    if _ACCOUNTS_CACHE is not None:
        return _ACCOUNTS_CACHE

    from app.config import DATA_DIR
    path = data_dir or DATA_DIR
    file_path = path / "accounts.json"

    if not file_path.exists():
        logger.error("Accounts file not found: %s", file_path)
        return []

    with open(file_path, "r") as f:
        _ACCOUNTS_CACHE = json.load(f)

    logger.info("Loaded %d accounts", len(_ACCOUNTS_CACHE))
    return _ACCOUNTS_CACHE


def build_account_map(data_dir: Path | None = None) -> dict[str, dict]:
    """Build a lookup dictionary of account_id -> account."""
    accounts = load_accounts(data_dir)
    return {a["account_id"]: a for a in accounts}


def get_account_tickets(
    account_id: str,
    tickets: list[dict] | None = None,
    days: int = 90,
) -> list[dict]:
    """Get tickets for a specific account within the last N days."""
    from datetime import datetime, timedelta, timezone

    if tickets is None:
        tickets = load_tickets()

    cutoff = datetime.now(timezone.utc) - timedelta(days=days)

    return [
        t
        for t in tickets
        if t["account_id"] == account_id
        and datetime.fromisoformat(t["created_at"].replace("Z", "+00:00")) > cutoff
    ]


def get_ticket_by_id(ticket_id: str, tickets: list[dict] | None = None) -> Optional[dict]:
    """Find a ticket by its ID."""
    if tickets is None:
        tickets = load_tickets()
    for t in tickets:
        if t["ticket_id"] == ticket_id:
            return t
    return None


def get_account_by_id(account_id: str, data_dir: Path | None = None) -> Optional[dict]:
    """Find an account by its ID."""
    account_map = build_account_map(data_dir)
    return account_map.get(account_id)
