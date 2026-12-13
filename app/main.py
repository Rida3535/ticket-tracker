"""FastAPI entrypoint for the Mini Ticket Tracker."""

from contextlib import asynccontextmanager
import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, status as http_status

from app import db
from app.schemas import TicketCreate, TicketOut, TicketUpdate, Priority, Status

load_dotenv()

DEFAULT_DB_PATH = Path(os.getenv("DB_PATH", "tickets.db"))


def create_app(db_path: Path | None = None) -> FastAPI:
    resolved_db = db_path or DEFAULT_DB_PATH

    if db_path is not None:
        db.init_db(resolved_db)

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        db.init_db(resolved_db)
        yield

    application = FastAPI(
        title="Mini Ticket Tracker API",
        version="0.2.0",
        lifespan=lifespan,
    )
    application.state.db_path = resolved_db

    @application.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @application.get("/tickets", response_model=list[TicketOut])
    def get_tickets(
        priority: Priority | None = None,
        status: Status | None = None,
    ) -> list[dict]:
        return db.list_tickets(
            application.state.db_path,
            priority=priority,
            status=status,
        )

    @application.post(
        "/tickets",
        response_model=TicketOut,
        status_code=http_status.HTTP_201_CREATED,
    )
    def post_ticket(payload: TicketCreate) -> dict:
        if not payload.title.strip():
            raise HTTPException(
                status_code=http_status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="Title cannot be blank whitespace.",
            )

        return db.create_ticket(
            application.state.db_path,
            title=payload.title,
            description=payload.description,
            priority=payload.priority,
        )

    @application.patch("/tickets/{ticket_id}", response_model=TicketOut)
    def patch_ticket(ticket_id: int, payload: TicketUpdate) -> dict:
        updated = db.update_ticket(
            application.state.db_path,
            ticket_id,
            status=payload.status,
            priority=payload.priority,
        )

        if updated is None:
            raise HTTPException(
                status_code=http_status.HTTP_404_NOT_FOUND,
                detail="Ticket not found",
            )

        return updated

    @application.delete(
        "/tickets/{ticket_id}",
        status_code=http_status.HTTP_204_NO_CONTENT,
    )
    def remove_ticket(ticket_id: int) -> None:
        deleted = db.delete_ticket(
            application.state.db_path,
            ticket_id,
        )

        if not deleted:
            raise HTTPException(
                status_code=http_status.HTTP_404_NOT_FOUND,
                detail="Ticket not found",
            )

    return application


app = create_app()
