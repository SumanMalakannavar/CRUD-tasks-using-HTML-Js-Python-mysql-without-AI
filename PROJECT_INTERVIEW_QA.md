# Users CRUD Project: Interview Questions and Answers

Use these answers to explain the implementation in this repository. Adapt them to your own experience rather than memorizing them word for word.

## Project overview

### 1. What does this project do?

It is a single-page user-management application. Users can create, view, edit, and delete records. The UI is built with HTML, CSS, and JavaScript; a FastAPI service exposes JSON endpoints; and MySQL persists the data.

### 2. Describe the architecture and request flow.

The browser loads the page and static assets from FastAPI. JavaScript calls the API using `fetch`. FastAPI validates incoming JSON with Pydantic, calls MySQL Connector/Python to execute SQL, and returns JSON. The browser then updates the list and displays a status message.

### 3. Why use FastAPI?

FastAPI provides typed route declarations, Pydantic request validation, standard HTTP error handling, and generated OpenAPI documentation. Its interactive docs at `/docs` make it convenient to inspect and manually try the API.

### 4. What is the role of each project file?

- `main.py`: FastAPI setup, validation models, database helper, password hashing, and route handlers.
- `static/index.html`: form and user-list markup.
- `static/app.js`: fetch requests, event handling, form state, and DOM rendering.
- `static/style.css`: visual layout and responsive styling.
- `requirements.txt`: Python dependencies.

## API and data

### 5. Which CRUD endpoints are implemented?

- `GET /api/users` lists users.
- `POST /api/users` creates a user.
- `PUT /api/users/{user_id}` updates a user.
- `DELETE /api/users/{user_id}` deletes a user.

The home route serves the frontend at `/`.

### 6. How does request validation work?

`UserCreate` and `UserUpdate` are Pydantic models. They constrain field lengths, and validators trim names and email text and reject empty results. The create password must be at least 8 characters. FastAPI returns `422 Unprocessable Entity` when request validation fails.

### 7. How is duplicate email handled?

The database has a unique constraint on `email`, which is the authoritative protection against duplicates, including concurrent requests. The create and update handlers catch MySQL's duplicate-key error and return `409 Conflict`.

### 8. How does the update endpoint handle an unchanged password?

An update may omit the password or send an empty string. The Pydantic validator normalizes an empty string to `None`; the endpoint then updates the name and email without changing the stored password. A provided non-empty password is hashed and saved.

### 9. Why use parameterized SQL?

The MySQL connector receives SQL placeholders and a separate tuple of values. Separating data from SQL syntax prevents user-provided values from being interpreted as SQL commands and makes the query safer against SQL injection.

### 10. How are database connections cleaned up?

The `database_cursor` context manager opens a connection and cursor, yields them to the route, and closes both in `finally` blocks. This ensures cleanup after normal completion or an exception.

### 11. Why does the list endpoint not return passwords?

The query selects only `id`, `first_name`, `last_name`, and `email`. Password hashes are sensitive credentials and should not be exposed to the browser or API consumers.

### 12. What happens if a user ID is missing?

The update handler checks whether the row exists before updating. Delete checks the affected-row count. Both return `404 Not Found` when the requested record does not exist.

### 13. What does the database startup hook do?

When FastAPI starts, it runs `CREATE TABLE IF NOT EXISTS users`. This initializes the table if the database already exists. It does not create the MySQL database itself, so the database must be created and configured first.

## Security and reliability

### 14. How are passwords stored?

The app generates a new random 16-byte salt for each password and derives a hash with `hashlib.pbkdf2_hmac` using SHA-256 and 310,000 iterations. The stored string includes the algorithm, iteration count, salt, and hash. The project has no login endpoint, so hash verification is not currently implemented.

### 15. What is the purpose of a salt?

A unique random salt ensures that identical passwords produce different stored hashes and makes precomputed hash tables less useful. The salt is stored alongside the derived hash; it does not need to be secret.

### 16. What errors can the API return?

The API uses `404` for unknown user IDs, `409` for duplicate email addresses, `422` for invalid request data, and `503` when a database operation fails. Database details are logged on the server rather than returned to the client.

### 17. Does the application implement authentication or authorization?

No. Anyone who can reach this development API can call its CRUD routes. A real deployment would need an identity system, authorization checks, HTTPS, secure secret handling, and appropriate network restrictions.

### 18. Does the backend fully validate email addresses?

Not currently. The HTML form uses `type="email"`, while the backend trims the value and checks its length. Server-side semantic email validation could be added with a suitable validator and dependency.

### 19. How does the frontend reduce the risk of script injection when rendering records?

The JavaScript creates DOM elements and assigns user-controlled values with `textContent`. It does not construct table rows by inserting those values through `innerHTML`.

### 20. How does the frontend handle API failures?

The shared `request` helper checks `response.ok` and throws an error using the API's `detail` when available. Callers catch the error and display it in the page's status notice.

## Design discussion and improvements

### 21. Why use a unique constraint in the database as well as checking for errors in Python?

Application-level checks alone can race: two requests can both check that an email is unused before either inserts. The database constraint is atomic and authoritative; the Python handler translates its error into a useful HTTP response.

### 22. What does a transaction do in this project?

The write handlers call `commit()` after the SQL operation so successful changes are persisted. If a database operation fails before commit, the change is not treated as successful by the handler.

### 23. Why is the API and UI served from the same origin?

Serving the static page and API from one FastAPI process keeps local setup simple and avoids cross-origin configuration for this small project. A separately deployed frontend would need carefully configured CORS rules.

### 24. How would you test this application?

I would add API tests using FastAPI's test client, with database access isolated through a test database or a mocked connection. Tests should cover valid CRUD operations, validation failures, duplicate email, missing IDs, password omission on listing, and database failures. Frontend behavior could be checked with browser automation.

### 25. What would you improve before production?

I would add authentication and authorization, stronger request semantics, email validation, schema migrations, automated tests, secure deployment configuration, monitoring, and a least-privilege database account. I would also consider pagination and a connection pool for larger workloads.

### 26. Why is pagination useful for the user list?

The current endpoint returns every user. As the table grows, pagination limits response size and database work, improves page loading time, and allows the UI to request only the current page.

### 27. How would you add authentication without exposing stored passwords?

I would add a login endpoint that retrieves the stored salt and parameters and verifies the submitted password using a constant-time comparison of the derived hash. On success, the service would issue a secure session or token, then enforce authorization on protected endpoints. The current project has no login flow, so this is a proposed extension rather than existing behavior.
