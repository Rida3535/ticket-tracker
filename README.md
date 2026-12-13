# Mini Task/Ticket Tracker

A task and ticket management application built with **FastAPI, SQLite, Pydantic, Streamlit, and pytest**.

This project was developed as part of the NED AI Engineering Bootcamp – Class 5 integration assignment.

## Features

- Create tickets with a title, description, and priority.
- View all existing tickets.
- Update ticket status.
- Store ticket information in an SQLite database.
- Validate user input using Pydantic.
- Handle missing tickets with HTTP 404 responses.
- Test API functionality using pytest.
- Interact with the application through a Streamlit interface.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| FastAPI | Backend REST API |
| SQLite | Database |
| Pydantic | Data validation and schemas |
| Streamlit | User interface |
| HTTPX | HTTP requests from Streamlit |
| Pytest | Automated testing |
| Git & GitHub | Version control |

## Project Structure

```text
ticket_tracker_API/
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

## Setup and Installation

### 1. Clone the repository

```bash
git clone <your-github-repository-url>
cd ticket_tracker_API
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**macOS/Linux:**

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root and copy the configuration from `.env.example`.

The application uses environment variables for database and API configuration.

## Run the Application

The application requires two running processes.

### Terminal 1: Start the FastAPI backend

```bash
uvicorn app.main:app --reload
```

Backend URL:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

Health check:

http://127.0.0.1:8000/health

### Terminal 2: Start the Streamlit frontend

Activate the virtual environment in the second terminal, then run:

```bash
streamlit run ui/streamlit_app.py
```

Frontend URL:

http://localhost:8501

Keep both terminals running while using the application.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check API health |
| POST | `/tickets` | Create a new ticket |
| GET | `/tickets` | Retrieve all tickets |
| PATCH | `/tickets/{ticket_id}` | Update ticket status or priority |

### Ticket Priorities

- `low`
- `medium`
- `high`

### Ticket Statuses

- `open`
- `in_progress`
- `done`

## Run Automated Tests

Run the test suite from the project root:

```bash
pytest -v
```

### Test Coverage

The project includes five automated tests:

1. Health endpoint response.
2. Ticket creation and retrieval.
3. Ticket status update.
4. Invalid priority validation (HTTP 422).
5. Missing ticket handling (HTTP 404).

**Latest test result: 5 passed.**

Each test
