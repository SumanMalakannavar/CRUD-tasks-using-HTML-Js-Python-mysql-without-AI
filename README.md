# Users CRUD Full-Stack Application

A small full-stack CRUD application for creating, viewing, editing, and deleting users. The browser UI is built with HTML, CSS, and JavaScript; the REST API uses Python and FastAPI; and MySQL stores user records.

## Contents

- [Features](#features)
- [Technology and project structure](#technology-and-project-structure)
- [Requirements](#requirements)
- [Installation and setup](#installation-and-setup)
- [Run and verify the application](#run-and-verify-the-application)
- [How the application works](#how-the-application-works)
- [REST API reference](#rest-api-reference)
- [Implementation examples](#implementation-examples)
- [Troubleshooting](#troubleshooting)
- [Security and production notes](#security-and-production-notes)
- [Interview preparation](#interview-preparation)

## Features

- Create, list, update, and delete users without leaving the page.
- Validate required fields and password length in the browser and API.
- Enforce unique email addresses in MySQL and return a conflict response for duplicates.
- Hash passwords with PBKDF2-HMAC-SHA256 and a random salt before storing them.
- Never include password hashes in user-list responses.
- Provide interactive API documentation through FastAPI.

## Technology and project structure

| Path | Responsibility |
| --- | --- |
| `main.py` | FastAPI application, request validation, MySQL access, password hashing, and API routes |
| `static/index.html` | CRUD page structure and form |
| `static/app.js` | Browser API calls, event handling, and user-list rendering |
| `static/style.css` | Responsive page styling |
| `requirements.txt` | Python package dependencies |

The browser and API are served from the same origin. JavaScript sends JSON requests to `/api/users`; FastAPI validates requests and executes parameterized SQL queries against MySQL.

## Requirements

- Python 3.10 or newer
- MySQL Server, running locally or reachable from this computer
- PowerShell on Windows (commands below use PowerShell syntax)
- A modern web browser

## Installation and setup

Run the following commands from the repository folder.

### 1. Create the MySQL database

Start MySQL, then create the database using MySQL Workbench or a MySQL command-line client:

```sql
CREATE DATABASE CRUD;
```

The application creates the `users` table when it starts, but the database itself must exist first. The table is equivalent to:

```sql
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(254) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
);
```

Use a MySQL account that can connect to `CRUD`, create the `users` table on first startup, and perform CRUD operations on it. For a shared or production database, use a dedicated account with only the permissions the app needs instead of an administrator account.

### 2. Create a virtual environment and install dependencies

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
```

If PowerShell blocks virtual-environment activation, either allow it for the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Or install and run using the virtual environment's Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. Configure the MySQL connection

The application reads these environment variables when Python imports `main.py`:

| Variable | Default | Description |
| --- | --- | --- |
| `MYSQL_HOST` | `127.0.0.1` | MySQL server address |
| `MYSQL_PORT` | `3306` | MySQL server port |
| `MYSQL_USER` | `root` | MySQL username |
| `MYSQL_PASSWORD` | empty | MySQL password |
| `MYSQL_DATABASE` | `CRUD` | Existing database name |

Set values for the current PowerShell window before starting the app. Replace the example password with the password configured for your MySQL account:

```powershell
$env:MYSQL_HOST = "127.0.0.1"
$env:MYSQL_PORT = "3306"
$env:MYSQL_USER = "root"
$env:MYSQL_PASSWORD = "your-mysql-password"
$env:MYSQL_DATABASE = "CRUD"
```

If your local `root` account has no password, set `$env:MYSQL_PASSWORD = ""`. These environment variables are not saved after the PowerShell window closes. Do not commit real credentials to source control.

## Run and verify the application

With the virtual environment active and MySQL running:

```powershell
py -m uvicorn main:app --reload
```

Alternatively, without activating the virtual environment:

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Open the app and API docs:

- Web application: <http://127.0.0.1:8000/>
- Interactive API documentation: <http://127.0.0.1:8000/docs>

To stop the development server, press `Ctrl+C` in the terminal where Uvicorn is running.

Check Python syntax before starting the server:

```powershell
py -m py_compile main.py
```

### Try the API from PowerShell

List users:

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/users"
```

Create a user:

```powershell
$newUser = @{
    first_name = "Ada"
    last_name = "Lovelace"
    email = "ada@example.com"
    password = "example-password-123"
} | ConvertTo-Json

$createdUser = Invoke-RestMethod `
    -Uri "http://127.0.0.1:8000/api/users" `
    -Method Post `
    -ContentType "application/json" `
    -Body $newUser
```

The response includes the new user's ID and a message, not the password or password hash. Use that ID to update or delete the user:

```powershell
$userId = $createdUser.id

$updatedUser = @{
    first_name = "Ada"
    last_name = "Byron"
    email = "ada@example.com"
    password = ""
} | ConvertTo-Json

Invoke-RestMethod `
    -Uri "http://127.0.0.1:8000/api/users/$userId" `
    -Method Put `
    -ContentType "application/json" `
    -Body $updatedUser

Invoke-RestMethod `
    -Uri "http://127.0.0.1:8000/api/users/$userId" `
    -Method Delete
```

An empty or omitted password during an update keeps the existing password. A non-empty password must contain at least 8 characters.

## How the application works

1. The browser loads `/`, which returns `static/index.html`. The page then loads `/static/style.css` and `/static/app.js`.
2. On page load, JavaScript sends `GET /api/users` and renders the returned records.
3. The form sends JSON to `POST /api/users` to create a record or `PUT /api/users/{id}` to edit one.
4. The Delete button sends `DELETE /api/users/{id}` after the user confirms the action.
5. FastAPI validates input with Pydantic models, uses parameterized MySQL queries, and commits successful writes.
6. MySQL enforces the unique email constraint. The API maps duplicate-email errors to HTTP `409 Conflict`.

The database connection helper opens a connection and cursor for an operation, then closes both. The `users` table is initialized during FastAPI startup if it does not already exist.

## REST API reference

Base URL: `http://127.0.0.1:8000`

| Method | Endpoint | Purpose | Success response |
| --- | --- | --- | --- |
| `GET` | `/api/users` | List users, newest first | JSON array containing `id`, `first_name`, `last_name`, and `email` |
| `POST` | `/api/users` | Create a user | `201 Created`, new ID and message |
| `PUT` | `/api/users/{id}` | Update a user | Message |
| `DELETE` | `/api/users/{id}` | Delete a user | Message |

Example create request:

```json
{
  "first_name": "Ada",
  "last_name": "Lovelace",
  "email": "ada@example.com",
  "password": "example-password-123"
}
```

Example update request (omit `password` or use an empty string to keep the current password):

```json
{
  "first_name": "Ada",
  "last_name": "Byron",
  "email": "ada@example.com",
  "password": ""
}
```

Common error responses:

| Status | Meaning |
| --- | --- |
| `404 Not Found` | The requested user ID does not exist |
| `409 Conflict` | The email address is already used by another user |
| `422 Unprocessable Entity` | The request body is missing required fields or fails validation |
| `503 Service Unavailable` | A database operation failed; check the server log and MySQL configuration |

## Implementation examples

### Request validation

Pydantic models declare field limits and reject blank names and email strings after trimming whitespace. FastAPI uses these models to validate the JSON request body and produce a `422` response for invalid input.

```python
class UserCreate(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=8, max_length=200)
```

The browser additionally uses HTML input constraints, including `type="email"` and `minlength="8"` for the password. Server-side validation remains necessary because clients can bypass browser checks.

### Password hashing

Passwords are not stored as plaintext. Each password uses a fresh random salt and PBKDF2-HMAC-SHA256:

```python
salt = secrets.token_bytes(16)
password_hash = hashlib.pbkdf2_hmac(
    "sha256", password.encode("utf-8"), salt, PASSWORD_ITERATIONS
)
```

The stored value includes the algorithm, iteration count, salt, and derived hash so it can be verified by a future authentication feature. This project does not currently implement login or password verification.

### Parameterized database writes

SQL values are passed separately from the SQL statement, rather than interpolated into SQL text:

```python
cursor.execute(
    """
    INSERT INTO users (first_name, last_name, email, password)
    VALUES (%s, %s, %s, %s)
    """,
    (user.first_name, user.last_name, user.email, hash_password(user.password)),
)
```

This is the MySQL Connector/Python placeholder syntax and helps prevent SQL injection for these values.

### Frontend request and safe rendering

The frontend sends JSON with `fetch`. It creates table cells with `textContent` rather than inserting user-supplied values as HTML:

```javascript
const response = await fetch("/api/users", {
  headers: { "Content-Type": "application/json" },
});
const users = await response.json();
```

`static/app.js` handles API errors, displays status messages, refreshes the list after writes, and switches the form between create and edit modes.

## Troubleshooting

### `No module named uvicorn`

Install the declared requirements into the same Python environment used to run the app:

```powershell
py -m pip install -r requirements.txt
```

If using a virtual environment, activate it first or run `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`.

### `Unknown database 'CRUD'`

Create the database in MySQL before starting the app:

```sql
CREATE DATABASE CRUD;
```

The startup hook creates the `users` table, not the database.

### MySQL access denied or connection refused

- Confirm the MySQL service is running and listening on the configured host and port.
- Check `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_HOST`, `MYSQL_PORT`, and `MYSQL_DATABASE`.
- Export the variables in the same PowerShell window before launching Uvicorn.
- Read the terminal error; startup and database errors are logged there.

### Port 8000 is already in use

Start Uvicorn on another port and use that port in the browser:

```powershell
py -m uvicorn main:app --reload --port 8001
```

Then visit <http://127.0.0.1:8001/>.

## Security and production notes

- This is a learning project, not a production-ready identity system. It has no authentication or authorization; anyone who can reach the API can use its CRUD routes.
- Keep MySQL credentials out of source control and avoid using a database administrator account in a deployed environment.
- Use HTTPS and appropriate network restrictions before making an instance reachable outside your development computer.
- Passwords are hashed, but the project has no login endpoint and does not verify stored hashes.
- Browser email validation is provided by the HTML form; the API currently enforces trimming and string length, not full email-address semantics.
- For a production system, consider schema migrations, automated tests, structured deployment configuration, rate limiting, and operational monitoring.

## Interview preparation

- [Project interview questions and answers](PROJECT_INTERVIEW_QA.md)
- [Common Python full-stack interview questions and answers](PYTHON_FULLSTACK_INTERVIEW_QA.md)
