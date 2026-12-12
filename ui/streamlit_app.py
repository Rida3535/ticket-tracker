"""Streamlit UI for the Mini Ticket Tracker."""

import os

import httpx
import streamlit as st
from dotenv import load_dotenv

# Load environment variables.
load_dotenv()

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")

# Page configuration.
st.set_page_config(page_title="Mini Ticket Tracker", layout="centered")
st.title("Mini Ticket Tracker")


# --------------------------------------------------
# 1. Create a new ticket using POST /tickets
# --------------------------------------------------

with st.form("create_ticket"):
    st.subheader("New Ticket")

    title = st.text_input(
        "Title",
        placeholder="Add PATCH endpoint for ticket status",
    )

    description = st.text_area(
        "Description",
        placeholder="Optional context",
    )

    priority = st.selectbox(
        "Priority",
        options=["low", "medium", "high"],
        index=1,
    )

    submitted = st.form_submit_button("Create Ticket")

    if submitted:
        try:
            resp = httpx.post(
                f"{API_URL}/tickets",
                json={
                    "title": title,
                    "description": description,
                    "priority": priority,
                },
                timeout=5.0,
            )

            if resp.status_code == 201:
                st.success("Ticket created successfully!")
                st.rerun()

            else:
                st.error(f"Error ({resp.status_code}): {resp.text}")

        except httpx.HTTPError as exc:
            st.error(f"API request failed: {exc}")


# --------------------------------------------------
# 2. Retrieve all tickets using GET /tickets
# --------------------------------------------------

st.subheader("All Tickets")

try:
    list_resp = httpx.get(
        f"{API_URL}/tickets",
        timeout=5.0,
    )

    list_resp.raise_for_status()
    tickets = list_resp.json()

except httpx.HTTPError as exc:
    st.warning(f"Could not load tickets from {API_URL}: {exc}")
    tickets = []


# --------------------------------------------------
# 3. Display tickets and update status using PATCH
# --------------------------------------------------

if not tickets:
    st.info("No tickets yet.")

else:
    for ticket in tickets:

        st.markdown(
            f"**#{ticket['id']} {ticket['title']}** "
            f"| Priority: `{ticket['priority']}` "
            f"| Status: `{ticket['status']}`"
        )

        if ticket["description"]:
            st.caption(ticket["description"])

        # Form for updating an individual ticket.
        with st.form(f"update_ticket_{ticket['id']}"):

            new_status = st.selectbox(
                "Update status",
                options=["open", "in_progress", "done"],
                index=["open", "in_progress", "done"].index(ticket["status"]),
                key=f"status_{ticket['id']}",
            )

            update_submitted = st.form_submit_button("Update Status")

            if update_submitted:

                try:
                    update_resp = httpx.patch(
                        f"{API_URL}/tickets/{ticket['id']}",
                        json={"status": new_status},
                        timeout=5.0,
                    )

                    if update_resp.status_code == 200:
                        st.success("Ticket status updated successfully!")
                        st.rerun()

                    else:
                        st.error(
                            f"Update failed ({update_resp.status_code}): "
                            f"{update_resp.text}"
                        )

                except httpx.HTTPError as exc:
                    st.error(f"API request failed: {exc}")

        st.divider()
