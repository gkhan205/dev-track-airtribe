# DevTrack

A minimal backend API for tracking engineering bugs and issues, built with Django.

## How to run the project

```bash
# 1. Clone the repo and navigate into it
git clone https://github.com/gkhan205/dev-track-airtribe.git
cd dev-track

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start the server
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000`

## Endpoints

### Reporter endpoints

| Method | URL | Description |
|--------|-----|-------------|
| POST | `/api/reporters/` | Create a new reporter |
| GET | `/api/reporters/` | Get all reporters |
| GET | `/api/reporters/?id=1` | Get a single reporter by ID |

**Example — create a reporter:**
```json
POST /api/reporters/
{
  "id": 1,
  "name": "Alice Smith",
  "email": "alice@example.com",
  "team": "backend"
}
```

### Issue endpoints

| Method | URL | Description |
|--------|-----|-------------|
| POST | `/api/issues/` | Create a new issue |
| GET | `/api/issues/` | Get all issues |
| GET | `/api/issues/?id=1` | Get a single issue by ID |
| GET | `/api/issues/?status=open` | Get all issues filtered by status |

**Example — create a critical issue:**
```json
POST /api/issues/
{
  "id": 1,
  "title": "Login button not working on mobile",
  "description": "Users on iOS 17 cannot tap the login button",
  "status": "open",
  "priority": "critical",
  "reporter_id": 1
}
```

**Response — 201 Created:**
```json
{
  "id": 1,
  "title": "Login button not working on mobile",
  "description": "Users on iOS 17 cannot tap the login button",
  "status": "open",
  "priority": "critical",
  "reporter_id": 1,
  "created_at": "2026-06-18 10:30:00.000000",
  "message": "[URGENT] Login button not working on mobile — needs immediate attention"
}
```

**Response — 400 Bad Request (validation failure):**
```json
{
  "error": "Title cannot be empty"
}
```

**Response — 404 Not Found:**
```json
{
  "error": "Issue not found"
}
```

Valid values:
- `status`: `open`, `in_progress`, `resolved`, `closed`
- `priority`: `low`, `medium`, `high`, `critical`

## Design decision

**I used a single view function per resource to handle both GET and POST requests, rather than writing a separate function for each action.**

For example, `reporters_view` handles creating a reporter (POST) and fetching reporters (GET) in one place. Inside the function I check `request.method` to decide what to do. I could have written three separate functions — `create_reporter`, `get_all_reporters`, `get_reporter_by_id`, but that would mean more functions to keep track of and more URL patterns to wire up. 

Keeping everything for one resource in one function makes it easier to see all the behaviour in one place. The tradeoff is that the function is a bit longer, but for a small project like this it is easier to follow.

**I also defined a fixed set of accepted values for `status` and `priority` directly in the `Issue` class.**

Rather than accepting any string a user sends, the `Issue` model holds two lists — `ALLOWED_STATUSES` and `ALLOWED_PRIORITIES` — and the `validate()` method checks the submitted value against them. If someone sends `"priority": "urgent"` or `"status": "pending"`, they get a clear 400 error back instead of bad data silently ending up in the system. This keeps the data consistent and makes the API easier to use correctly.

## Screenshots

#### Create Reporter
![Create Reporter](/images/create-reporter.png)

#### List Reporters
![List Reported](/images/list-reporter.png)

#### Error Create Issue
![Error Create Issue](/images/error-create-issue.png)

#### Create Issue
![Create Issue](/images/create-issue.png)

#### List Issues
![List Issues](images/list-issues.png)