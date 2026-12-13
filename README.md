# Mini Task / Ticket Tracker

A task management application built with **FastAPI, SQLite, Pydantic, Streamlit, and pytest** as part of the NED AI Engineering Bootcamp — Week 1, Day 2, Class 5 project.

The application allows users to create, view, filter, update, and delete tickets through an interactive Streamlit interface connected to a FastAPI backend.

## Features

- **Create Tickets:** Add tickets with a title, description, and priority.
- **View Tickets:** Retrieve and display saved tickets from the SQLite database.
- **Update Tickets:** Change a ticket's status and/or priority.
- **Filter Tickets:** Filter tickets by priority, status, or both.
- **Delete Tickets:** Remove tickets with a confirmation step.
- **Timestamp Display:** Show formatted ticket creation dates and times.
- **Input Validation:** Validate ticket titles, priorities, and statuses using Pydantic.
- **Error Handling:** Return appropriate HTTP errors, including 404 for tickets that do not exist.
- **Automated Testing:** Verify API functionality and validation using pytest.
- **Interactive UI:** Manage tickets through a Streamlit frontend.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| FastAPI | Backend REST API |
| SQLite | Database storage |
| Pydantic | Data validation |
| Streamlit | Interactive frontend |
| HTTPX | API communication |
| pytest | Automated testing |
| Git & GitHub | Version control |

## Project Structure

```text
ticket-tracker/
│
├── app/
│   ├── __init__.py
│   ├── db.py
│   ├── main.py
│   └── schemas.py
│
├── ui/
│   └── streamlit_app.py
│
├── tests/
│   └── test_tickets.py
│
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

The SQLite database is created automatically when the application starts.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Rida3535/ticket-tracker.git
cd ticket-tracker
```

### 2. Create a virtual environment

```bash
py -3.13 -m venv .venv
```

### 3. Activate the virtual environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure environment variables

Copy `.env.example` and create a local `.env` file.

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

Keep `.env` private. Do not commit it to Git.

## Running the Application

The application requires the FastAPI backend and Streamlit frontend to run in separate terminals.

### 1. Start the FastAPI backend

```bash
python -m uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

**FastAPI Interactive Documentation:**

```text
http://127.0.0.1:8000/docs
```

**Health Check:**

```text
http://127.0.0.1:8000/health
```

Expected response:

```json
{
  "status": "ok"
}
```

### 2. Start the Streamlit frontend

Open a second terminal, activate the virtual environment, and run:

```bash
python -m streamlit run ui/streamlit_app.py
```

The interactive application will open in your browser.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check API health |
| POST | `/tickets` | Create a new ticket |
| GET | `/tickets` | Retrieve all tickets |
| PATCH | `/tickets/{ticket_id}` | Update ticket status and/or priority |
| DELETE | `/tickets/{ticket_id}` | Delete a ticket |

### Filtering Tickets

The GET endpoint supports optional priority and status filters.

Example:

```text
GET /tickets?priority=high
```

```text
GET /tickets?status=open
```

```text
GET /tickets?priority=high&status=open
```

### Supported Values

**Priority:**
- `low`
- `medium`
- `high`

**Status:**
- `open`
- `in_progress`
- `done`

Invalid values and empty ticket titles are rejected with HTTP 422 responses. Requests for nonexistent ticket IDs return HTTP 404.

## Running Tests

Run the automated test suite from the project root:

```bash
pytest -v
```

The tests use temporary database files through pytest's `tmp_path` fixture to prevent test operations from affecting the application's local database.

### Test Coverage

The test suite includes 10 tests covering:

1. API health check.
2. Ticket creation and retrieval.
3. Ticket status updates.
4. Invalid priority validation.
5. Updating a nonexistent ticket (404).
6. Filtering tickets by priority.
7. Filtering tickets by status.
8. Filtering by both priority and status.
9. Successful ticket deletion.
10. Deleting a nonexistent ticket (404).

**Latest test result: 10 passed.**

## Conclusion

This project brings together backend API development, database integration, data validation, frontend development, and automated testing in a single functional ticket management application.

It provides practical experience in building and testing a complete Python application, from database operations to an interactive user interface.