# Common Python Full-Stack Interview Questions and Answers

These concise answers cover Python, backend APIs, databases, browser development, security, and delivery. Expand each answer with examples from your own work during an interview.

## Python fundamentals

### 1. What are the main built-in collection types in Python?

`list` is an ordered, mutable sequence; `tuple` is an ordered, immutable sequence; `set` stores unique values; and `dict` maps hashable keys to values. Choose based on ordering, mutability, uniqueness, and lookup needs.

### 2. What is the difference between mutable and immutable objects?

Mutable objects can be changed in place, such as lists and dictionaries. Immutable objects, such as strings, integers, and tuples, cannot be changed after creation. This matters when objects are shared, used as dictionary keys, or passed to functions.

### 3. What is the difference between `==` and `is`?

`==` compares values for equality. `is` checks whether two references point to the same object. Use `is None` for a `None` check; do not use `is` as a general value comparison.

### 4. What is the difference between a shallow copy and a deep copy?

A shallow copy creates a new outer container but retains references to nested objects. A deep copy recursively copies nested objects. A shallow copy is often enough for flat data; deep copying can be expensive and may not suit objects with external resources.

### 5. What is a list comprehension?

A concise way to build a list from an iterable, optionally filtering values. For example, `[n * n for n in numbers if n > 0]` creates squares for positive numbers.

### 6. What are `*args` and `**kwargs`?

`*args` collects extra positional arguments into a tuple, and `**kwargs` collects extra keyword arguments into a dictionary. They are useful for flexible wrappers, but explicit parameters are clearer when the function's inputs are known.

### 7. What is a generator?

A generator produces values lazily, usually with `yield`, rather than storing all results at once. It can reduce memory use when processing large or streaming datasets.

### 8. What is a decorator?

A decorator wraps or modifies a function or class, commonly for cross-cutting behavior such as logging, authorization, caching, or timing. Python applies the decorated callable when defining the function.

### 9. What is a context manager?

A context manager sets up and reliably cleans up a resource around a block, using the `with` statement. Files and database connections are common examples. Implementations define `__enter__`/`__exit__` or use `contextlib`.

### 10. How does exception handling work in Python?

Use `try` for operations that may fail, `except` for specific expected exception types, and `finally` or a context manager for cleanup. Catching broad exceptions without handling or reporting them can hide defects.

### 11. What is the Global Interpreter Lock (GIL)?

In standard CPython builds, the GIL allows only one thread at a time to execute Python bytecode in a process. Threads can still help with I/O-bound work. CPU-bound parallelism often uses multiple processes or native code that releases the GIL. Python also has free-threaded builds, so discuss the runtime in use.

### 12. What is the difference between a thread and a process?

Threads share a process's memory and are relatively lightweight, which is useful for concurrent I/O. Processes have separate memory and can use multiple CPU cores for CPU-bound tasks, but require more resources and communication overhead.

### 13. What are type hints, and do they enforce types at runtime?

Type hints document intended types and enable static analysis and editor assistance. They are not generally enforced at runtime by Python itself; frameworks such as Pydantic can validate data at runtime.

### 14. Why use a virtual environment?

A virtual environment isolates a project's installed packages from other projects and the system Python installation. This helps make dependency versions reproducible and avoids conflicts.

## Backend and API development

### 15. What is REST?

REST is an architectural style for networked systems. A REST-style API exposes resources through URLs and uses HTTP methods such as `GET`, `POST`, `PUT`, `PATCH`, and `DELETE` with meaningful status codes. Statelessness and consistent resource semantics are important principles.

### 16. What is the difference between `PUT` and `PATCH`?

`PUT` generally replaces a resource representation and is expected to be idempotent. `PATCH` applies a partial change. APIs should document their exact semantics; this project uses `PUT` for its user update request.

### 17. What do common HTTP status codes mean?

- `200 OK`: successful request with a response.
- `201 Created`: a resource was created.
- `204 No Content`: successful request without a response body.
- `400 Bad Request`: malformed or unacceptable request.
- `401 Unauthorized`: authentication is missing or invalid.
- `403 Forbidden`: the caller is authenticated but not allowed.
- `404 Not Found`: resource does not exist.
- `409 Conflict`: request conflicts with existing state.
- `422 Unprocessable Entity`: request data failed validation.
- `500` and `503`: server failure and temporary service unavailability.

### 18. What is the difference between authentication and authorization?

Authentication answers "who is the caller?" Authorization answers "what is this caller allowed to do?" A secure API usually needs both.

### 19. What is request validation, and where should it happen?

Validation checks that incoming data has the expected shape and satisfies business constraints. Validate at the server boundary even if the frontend also validates; clients can be bypassed. Database constraints should enforce data invariants that must remain true under concurrency.

### 20. What is middleware?

Middleware runs around requests and responses, often for concerns such as logging, tracing, CORS, compression, and authentication. It should be used for cross-cutting behavior rather than business logic tied to one endpoint.

### 21. What is the difference between synchronous and asynchronous code?

Synchronous code waits for each operation to finish before continuing. Asynchronous code can suspend during I/O and let an event loop run other tasks. Async is useful for high-concurrency I/O when the libraries involved are also async; it does not automatically speed up CPU-bound work.

### 22. When would you use background tasks or a task queue?

Use a background task for short work that should not delay an HTTP response and does not need durable delivery. Use a queue and worker system for long-running, retryable, scheduled, or important jobs that must survive process restarts.

## Database concepts

### 23. What is a database index?

An index is an auxiliary data structure that speeds up lookups and ordering for selected columns, at the cost of storage and slower writes. Index columns used frequently in filters, joins, or sorting, and verify choices with query plans.

### 24. What is a unique constraint?

A unique constraint prevents multiple rows from having the same value (or same value combination) in the constrained column(s). It enforces integrity in the database and is safer than relying only on application-level pre-checks.

### 25. What is normalization?

Normalization organizes relational data to reduce unnecessary duplication and update anomalies. It commonly separates distinct entities into related tables while preserving relationships with keys. Over-normalization or premature denormalization can make an application harder to maintain.

### 26. What is a transaction?

A transaction groups database operations into a unit that can be committed or rolled back. ACID describes atomicity, consistency, isolation, and durability. Use transactions when related writes must succeed or fail together.

### 27. How do parameterized queries help prevent SQL injection?

They send SQL structure separately from user values, so input is treated as data rather than executable SQL. Never build a query by concatenating untrusted input.

### 28. What is a database migration?

A migration is a versioned, repeatable change to a database schema or data. Migration tooling helps teams apply, review, and roll back schema changes across development, test, and production environments.

### 29. What is the N+1 query problem?

It occurs when an application makes one query to load a collection and then an additional query for each item. The number of database round trips grows with the collection. Joins, eager loading, or batching can reduce the extra queries.

## Frontend and browser

### 30. What is the DOM?

The Document Object Model is the browser's object representation of an HTML document. JavaScript can read and update DOM nodes, attributes, and content.

### 31. What is the difference between `async`/`await` and a Promise?

A Promise represents the eventual result of asynchronous work. `async` functions return Promises, and `await` lets code express Promise-based control flow in a readable form. Errors can be handled using `try`/`catch`.

### 32. How should a frontend handle API errors?

Check the HTTP response status because `fetch` does not reject for ordinary `4xx` or `5xx` responses. Parse a useful error body when available, show clear feedback, and preserve the user's input when a write fails.

### 33. What is responsive web design?

Responsive design adapts layouts to different viewport sizes using flexible dimensions, media queries, and suitable input and content layouts. Test small screens and keyboard navigation as well as desktop sizes.

### 34. What is CORS?

Cross-Origin Resource Sharing is a browser-enforced policy that controls whether a page from one origin can read responses from another origin. Configure only the origins, methods, and headers an application needs. CORS is not an authentication mechanism.

## Security and reliability

### 35. How should passwords be stored?

Use a password-hashing function designed for passwords, with a unique random salt and an appropriate work factor. Argon2id is a common modern choice; bcrypt or PBKDF2 may be appropriate based on platform and policy. Never store plaintext passwords or use a fast general-purpose hash such as plain SHA-256 for password storage.

### 36. What are XSS and CSRF?

Cross-site scripting (XSS) occurs when untrusted content is executed as script in a user's browser; encode content and avoid unsafe HTML insertion. Cross-site request forgery (CSRF) tricks an authenticated browser into making an unwanted request; defenses depend on the authentication design and can include SameSite cookies and CSRF tokens.

### 37. How do you manage secrets?

Keep secrets out of source control and logs. Inject them through a secret manager or environment configuration appropriate to the deployment platform, restrict access, and rotate them if exposed.

### 38. How do you make an API reliable?

Use input validation, clear error responses, database constraints and transactions, timeouts, structured logs, health checks, monitoring, and tests. For retried operations, consider idempotency and avoid duplicate side effects.

### 39. What should you test in a full-stack application?

Use unit tests for isolated logic, API/integration tests for request and persistence behavior, and browser tests for important user workflows. Cover success paths, validation errors, permissions, missing records, and failure handling. Keep tests isolated and repeatable.

## Deployment and operations

### 40. What is the difference between development and production server setup?

Development servers often enable auto-reload and detailed diagnostics. Production should use a supported deployment server/process setup, controlled configuration, secure transport, logging and monitoring, and no development reload mode.

### 41. Why use environment variables for configuration?

They separate deployment-specific values from code, allowing the same build to run in different environments. Sensitive values still need secure storage and access controls; environment variables alone are not a complete secrets-management strategy.

### 42. What is caching, and what can go wrong?

Caching stores computed or fetched data to reduce latency and load. It introduces invalidation, staleness, consistency, and privacy concerns. Define a clear cache key, lifetime, and invalidation strategy.

### 43. How would you scale a Python web application?

First measure bottlenecks. Common steps include running multiple application workers, using a connection pool, optimizing queries and indexes, adding pagination and caching, and moving long tasks to a queue. Horizontal scaling also requires shared state and deployment-aware configuration.

### 44. How do you debug a slow endpoint?

Measure request duration and database timings, inspect logs and traces, profile Python code if needed, and examine the database query plan. Optimize the actual bottleneck rather than guessing, then compare measurements after the change.
