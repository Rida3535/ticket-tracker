"""Pytest suite for the Mini Ticket Tracker."""

import sys
from pathlib import Path

from fastapi.testclient import TestClient

STARTER_ROOT = Path(__file__).resolve().parents[1]

if str(STARTER_ROOT) not in sys.path:
    sys.path.insert(0, str(STARTER_ROOT))

from app.main import create_app


def _make_client(tmp_path: Path) -> TestClient:
    app = create_app(db_path=tmp_path / "test_tickets.db")
    return TestClient(app)


def test_health(tmp_path: Path) -> None:
    client = _make_client(tmp_path)
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_and_list_ticket(tmp_path: Path) -> None:
    client = _make_client(tmp_path)

    create_response = client.post(
        "/tickets",
        json={
            "title": "Finish Class 5 starter",
            "description": "Implement PATCH",
            "priority": "high",
        },
    )

    assert create_response.status_code == 201

    created = create_response.json()
    assert created["title"] == "Finish Class 5 starter"
    assert created["status"] == "open"
    assert created["priority"] == "high"

    list_response = client.get("/tickets")

    assert list_response.status_code == 200
    assert len(list_response.json()) == 1
    assert list_response.json()[0]["id"] == created["id"]


def test_update_ticket_status(tmp_path: Path) -> None:
    client = _make_client(tmp_path)

    created = client.post(
        "/tickets",
        json={"title": "Update me"},
    ).json()

    response = client.patch(
        f"/tickets/{created['id']}",
        json={"status": "done"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "done"


def test_create_ticket_invalid_priority(tmp_path: Path) -> None:
    client = _make_client(tmp_path)

    response = client.post(
        "/tickets",
        json={"title": "Bad priority", "priority": "critical"},
    )

    assert response.status_code == 422


def test_update_missing_ticket_returns_404(tmp_path: Path) -> None:
    client = _make_client(tmp_path)

    response = client.patch(
        "/tickets/9999",
        json={"status": "done"},
    )

    assert response.status_code == 404


def test_filter_tickets_by_priority(tmp_path: Path) -> None:
    client = _make_client(tmp_path)

    client.post(
        "/tickets",
        json={
            "title": "High priority",
            "priority": "high",
        },
    )
    client.post(
        "/tickets",
        json={
            "title": "Low priority",
            "priority": "low",
        },
    )

    response = client.get("/tickets?priority=high")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["priority"] == "high"


def test_filter_tickets_by_status(tmp_path: Path) -> None:
    client = _make_client(tmp_path)

    ticket = client.post(
        "/tickets",
        json={"title": "Completed task"},
    ).json()

    client.patch(
        f"/tickets/{ticket['id']}",
        json={"status": "done"},
    )

    response = client.get("/tickets?status=done")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["status"] == "done"


def test_filter_tickets_by_priority_and_status(
    tmp_path: Path,
) -> None:
    client = _make_client(tmp_path)

    ticket = client.post(
        "/tickets",
        json={"title": "High priority task", "priority": "high"},
    ).json()

    client.patch(
        f"/tickets/{ticket['id']}",
        json={"status": "done"},
    )

    client.post(
        "/tickets",
        json={"title": "Low priority task", "priority": "low"},
    )

    response = client.get("/tickets?priority=high&status=done")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["priority"] == "high"
    assert response.json()[0]["status"] == "done"


def test_delete_ticket(tmp_path: Path) -> None:
    client = _make_client(tmp_path)

    ticket = client.post(
        "/tickets",
        json={"title": "Ticket to delete"},
    ).json()

    response = client.delete(f"/tickets/{ticket['id']}")

    assert response.status_code == 204

    list_response = client.get("/tickets")
    assert list_response.status_code == 200
    assert list_response.json() == []


def test_delete_missing_ticket_returns_404(
    tmp_path: Path,
) -> None:
    client = _make_client(tmp_path)

    response = client.delete("/tickets/9999")

    assert response.status_code == 404
