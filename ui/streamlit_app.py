"""Streamlit frontend for the Mini Ticket Tracker."""

import os
from datetime import datetime

import httpx
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")

st.set_page_config(
    page_title="Mini Ticket Tracker",
    page_icon="🎫",
    layout="centered",
)

st.title("🎫 Mini Ticket Tracker")
st.caption("Create, manage, filter, and track your tickets.")


# -------------------- Constants --------------------

PRIORITY_BADGES = {
    "high": ":red-badge[HIGH]",
    "medium": ":orange-badge[MEDIUM]",
    "low": ":blue-badge[LOW]",
}

STATUS_LABELS = {
    "open": "🟡 Open",
    "in_progress": "🔵 In Progress",
    "done": "🟢 Done",
}

STATUS_OPTIONS = ["open", "in_progress", "done"]


# -------------------- Helper Functions --------------------


def format_timestamp(value: str) -> str:
    """Convert an ISO timestamp into readable local date and time."""
    try:
        timestamp = datetime.fromisoformat(value).astimezone()
        return timestamp.strftime("%b %d, %Y at %I:%M %p")
    except (ValueError, TypeError):
        return value


def api_request(method: str, endpoint: str, **kwargs):
    """Send a request to the FastAPI backend."""
    try:
        response = httpx.request(
            method,
            f"{API_URL}{endpoint}",
            timeout=10.0,
            **kwargs,
        )
        response.raise_for_status()
        return response

    except httpx.HTTPStatusError as exc:
        detail = exc.response.text

        try:
            detail = exc.response.json().get("detail", detail)
        except ValueError:
            pass

        st.error(f"API error ({exc.response.status_code}): {detail}")

    except httpx.HTTPError as exc:
        st.error(f"Could not connect to the API at {API_URL}: {exc}")

    return None


def update_ticket_status(ticket_id: int, selectbox_key: str) -> None:
    """Update ticket status when the dropdown changes."""
    new_status = st.session_state[selectbox_key]

    response = api_request(
        "PATCH",
        f"/tickets/{ticket_id}",
        json={"status": new_status},
    )

    if response is not None:
        st.toast(
            f"Ticket #{ticket_id} updated to {STATUS_LABELS[new_status]}",
            icon="✅",
        )
        st.rerun()


@st.dialog("Delete Ticket")
def confirm_delete_dialog():
    """Confirm deletion of the selected ticket."""

    ticket = st.session_state.get("ticket_to_delete")

    if ticket is None:
        return

    st.write(
        f"Are you sure you want to delete "
        f"**Ticket #{ticket['id']} — {ticket['title']}**?"
    )

    confirm_col, cancel_col = st.columns(2)

    with confirm_col:
        if st.button(
            "Yes, delete",
            type="primary",
            use_container_width=True,
        ):
            response = api_request(
                "DELETE",
                f"/tickets/{ticket['id']}",
            )

            if response is not None:
                st.session_state.pop("ticket_to_delete", None)

                st.toast(
                    f"Ticket #{ticket['id']} deleted.",
                    icon="🗑️",
                )

                st.rerun()

    with cancel_col:
        if st.button(
            "Cancel",
            use_container_width=True,
        ):
            st.session_state.pop("ticket_to_delete", None)
            st.rerun()


# -------------------- Create Ticket --------------------

with st.expander("➕ Create a New Ticket", expanded=False):

    with st.form(
        "create_ticket_form",
        clear_on_submit=True,
        border=False,
    ):
        title_col, priority_col = st.columns(
            [3, 1],
            vertical_alignment="bottom",
        )

        with title_col:
            title = st.text_input(
                "Ticket title",
                max_chars=120,
                placeholder="Enter a clear ticket title",
            )

        with priority_col:
            priority = st.selectbox(
                "Priority",
                ["low", "medium", "high"],
                index=1,
            )

        description = st.text_area(
            "Description",
            max_chars=500,
            placeholder="Add details about this ticket...",
            height=90,
        )

        submitted = st.form_submit_button(
            "Create Ticket",
            type="primary",
            use_container_width=True,
        )

        if submitted:
            if not title.strip():
                st.warning("Please enter a ticket title.")

            else:
                response = api_request(
                    "POST",
                    "/tickets",
                    json={
                        "title": title,
                        "description": description,
                        "priority": priority,
                    },
                )

                if response is not None:
                    st.toast(
                        "Ticket created successfully!",
                        icon="🎫",
                    )
                    st.rerun()


# -------------------- Ticket Filters --------------------

st.divider()

header_col, filter_col1, filter_col2 = st.columns(
    [2, 1, 1],
    vertical_alignment="bottom",
)

with header_col:
    st.subheader("All Tickets", anchor=False)

with filter_col1:
    priority_filter = st.selectbox(
        "Priority",
        ["All", "low", "medium", "high"],
        key="priority_filter",
    )

with filter_col2:
    status_filter = st.selectbox(
        "Status",
        ["All", "open", "in_progress", "done"],
        format_func=lambda value: ("All" if value == "All" else STATUS_LABELS[value]),
        key="status_filter",
    )


# -------------------- Fetch Tickets --------------------

params = {}

if priority_filter != "All":
    params["priority"] = priority_filter

if status_filter != "All":
    params["status"] = status_filter

response = api_request(
    "GET",
    "/tickets",
    params=params,
)


# -------------------- Ticket List --------------------

if response is not None:

    tickets = response.json()

    if not tickets:
        st.info(
            "No tickets found. Try changing your filters " "or create a new ticket."
        )

    else:
        st.caption(f"Showing {len(tickets)} ticket(s)")

        for ticket in tickets:

            # Always use the actual database ID.
            ticket_id = ticket["id"]
            status_key = f"status_{ticket_id}"

            with st.container(border=True):

                # Header: Actual ticket ID, title and priority
                title_col, badge_col = st.columns(
                    [5, 1],
                    vertical_alignment="center",
                )

                with title_col:
                    st.markdown(f"#### #{ticket_id} — {ticket['title']}")

                with badge_col:
                    st.markdown(
                        PRIORITY_BADGES.get(
                            ticket["priority"],
                            ticket["priority"].upper(),
                        )
                    )

                # Description
                if ticket["description"]:
                    st.write(ticket["description"])
                else:
                    st.caption("_No description provided._")

                st.divider()

                # Metadata and actions
                meta_col, status_col, delete_col = st.columns(
                    [2.5, 2, 1],
                    vertical_alignment="center",
                )

                with meta_col:
                    st.caption("CREATED")
                    st.caption(f"🕒 {format_timestamp(ticket['created_at'])}")

                with status_col:
                    st.selectbox(
                        "Status",
                        STATUS_OPTIONS,
                        index=STATUS_OPTIONS.index(ticket["status"]),
                        format_func=lambda value: STATUS_LABELS[value],
                        key=status_key,
                        label_visibility="collapsed",
                        on_change=update_ticket_status,
                        args=(ticket_id, status_key),
                    )

                with delete_col:
                    if st.button(
                        "🗑️ Delete",
                        key=f"delete_{ticket_id}",
                        use_container_width=True,
                    ):
                        st.session_state["ticket_to_delete"] = {
                            "id": ticket_id,
                            "title": ticket["title"],
                        }

                        st.rerun()


# -------------------- Delete Confirmation --------------------

if st.session_state.get("ticket_to_delete"):
    confirm_delete_dialog()
