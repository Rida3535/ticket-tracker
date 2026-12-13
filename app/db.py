"""SQLite persistence layer for the Mini Ticket Tracker."""

import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def _connect(db_path: Path) -> sqlite3.Connection:
    """Open a SQLite connection and return rows as dictionaries."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path) -> None:
    """Create the tickets table if it does not exist."""
    db_path.parent.mkdir(parents=True, exist_ok=True)

    with _connect(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                priority TEXT NOT NULL DEFAULT 'medium',
                status TEXT NOT NULL DEFAULT 'open',
                created_at TEXT NOT NULL
            )
        """)
        conn.commit()


def create_ticket(
    db_path: Path,
    title: str,
    description: str = "",
    priority: str = "medium",
) -> dict[str, Any]:
    """Create a ticket and return the inserted record."""
    created_at = datetime.now(UTC).isoformat()

    with _connect(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO tickets (title, description, priority, status, created_at)
            VALUES (?, ?, ?, 'open', ?)
            """,
            (title.strip(), description.strip(), priority, created_at),
        )
        conn.commit()

        row = conn.execute(
            "SELECT * FROM tickets WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()

    return dict(row)


def list_tickets(
    db_path: Path,
    priority: str | None = None,
    status: str | None = None,
) -> list[dict[str, Any]]:
    """Return tickets, optionally filtered by priority and status."""
    query = "SELECT * FROM tickets"
    conditions = []
    values = []

    if priority is not None:
        conditions.append("priority = ?")
        values.append(priority)

    if status is not None:
        conditions.append("status = ?")
        values.append(status)

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    query += " ORDER BY id DESC"

    with _connect(db_path) as conn:
        rows = conn.execute(query, values).fetchall()

    return [dict(row) for row in rows]


def get_ticket(db_path: Path, ticket_id: int) -> dict[str, Any] | None:
    """Return one ticket, or None if it does not exist."""
    with _connect(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM tickets WHERE id = ?",
            (ticket_id,),
        ).fetchone()

    return dict(row) if row is not None else None


def update_ticket(
    db_path: Path,
    ticket_id: int,
    status: str | None = None,
    priority: str | None = None,
) -> dict[str, Any] | None:
    """Update a ticket's status and/or priority."""
    existing_ticket = get_ticket(db_path, ticket_id)

    if existing_ticket is None:
        return None

    new_status = status if status is not None else existing_ticket["status"]
    new_priority = priority if priority is not None else existing_ticket["priority"]

    with _connect(db_path) as conn:
        conn.execute(
            """
            UPDATE tickets
            SET status = ?, priority = ?
            WHERE id = ?
            """,
            (new_status, new_priority, ticket_id),
        )
        conn.commit()

    return get_ticket(db_path, ticket_id)


def delete_ticket(db_path: Path, ticket_id: int) -> bool:
    """Delete a ticket. Return True if a ticket was deleted."""
    with _connect(db_path) as conn:
        cursor = conn.execute(
            "DELETE FROM tickets WHERE id = ?",
            (ticket_id,),
        )
        conn.commit()

    return cursor.rowcount > 0
