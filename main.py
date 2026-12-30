import hashlib
import logging
import os
import secrets
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

import mysql.connector
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from mysql.connector import Error as MySQLError
from pydantic import BaseModel, Field, field_validator


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
PASSWORD_ITERATIONS = 310_000

DATABASE_SETTINGS = {
    "host": os.getenv("MYSQL_HOST", "127.0.0.1"),
    "port": int(os.getenv("MYSQL_PORT", "3306")),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", ""),
    "database": os.getenv("MYSQL_DATABASE", "CRUD"),
}


class UserCreate(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=8, max_length=200)

    @field_validator("first_name", "last_name", "email")
    @classmethod
    def strip_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be empty.")
        return value


class UserUpdate(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=254)
    password: str | None = Field(default=None, max_length=200)

    @field_validator("first_name", "last_name", "email")
    @classmethod
    def strip_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be empty.")
        return value

    @field_validator("password")
    @classmethod
    def check_optional_password(cls, value: str | None) -> str | None:
        if value == "":
            return None
        if value is not None and len(value) < 8:
            raise ValueError("Password must be at least 8 characters.")
        return value


@contextmanager
def database_cursor(dictionary: bool = False) -> Iterator[tuple]:
    connection = mysql.connector.connect(**DATABASE_SETTINGS)
    try:
        cursor = connection.cursor(dictionary=dictionary)
        try:
            yield connection, cursor
        finally:
            cursor.close()
    finally:
        connection.close()


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PASSWORD_ITERATIONS
    )
    return f"pbkdf2_sha256${PASSWORD_ITERATIONS}${salt.hex()}${password_hash.hex()}"

def report_database_error(error: MySQLError) -> None:
    logger.exception("MySQL operation failed")
    raise HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail="Could not complete the database operation. Check the server logs and MySQL settings.",
    ) from error


def initialize_database() -> None:
    try:
        with database_cursor() as (connection, cursor):
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    first_name VARCHAR(100) NOT NULL,
                    last_name VARCHAR(100) NOT NULL,
                    email VARCHAR(254) NOT NULL UNIQUE,
                    password VARCHAR(255) NOT NULL
                )
                """
            )
            connection.commit()
    except MySQLError:
        logger.exception("Could not initialize the users table")
        raise


app = FastAPI(title="Users CRUD API")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.on_event("startup")
def on_startup() -> None:
    initialize_database()


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/users")
def list_users() -> list[dict]:
    try:
        with database_cursor(dictionary=True) as (_, cursor):
            cursor.execute(
                "SELECT id, first_name, last_name, email FROM users ORDER BY id DESC"
            )
            return cursor.fetchall()
    except MySQLError as error:
        report_database_error(error)


@app.post("/api/users", status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate) -> dict:
    try:
        with database_cursor() as (connection, cursor):
            cursor.execute(
                """
                INSERT INTO users (first_name, last_name, email, password)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    user.first_name,
                    user.last_name,
                    user.email,
                    hash_password(user.password),
                ),
            )
            connection.commit()
            return {"id": cursor.lastrowid, "message": "User created."}
    except mysql.connector.IntegrityError as error:
        if error.errno == 1062:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A user with this email address already exists.",
            ) from error
        report_database_error(error)
    except MySQLError as error:
        report_database_error(error)


@app.put("/api/users/{user_id}")
def update_user(user_id: int, user: UserUpdate) -> dict:
    try:
        with database_cursor(dictionary=True) as (connection, cursor):
            cursor.execute("SELECT id FROM users WHERE id = %s", (user_id,))
            if cursor.fetchone() is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="User not found."
                )

            if user.password:
                cursor.execute(
                    """
                    UPDATE users
                    SET first_name = %s, last_name = %s, email = %s, password = %s
                    WHERE id = %s
                    """,
                    (
                        user.first_name,
                        user.last_name,
                        user.email,
                        hash_password(user.password),
                        user_id,
                    ),
                )
            else:
                cursor.execute(
                    """
                    UPDATE users
                    SET first_name = %s, last_name = %s, email = %s
                    WHERE id = %s
                    """,
                    (user.first_name, user.last_name, user.email, user_id),
                )
            connection.commit()
            return {"message": "User updated."}
    except mysql.connector.IntegrityError as error:
        if error.errno == 1062:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A user with this email address already exists.",
            ) from error
        report_database_error(error)
    except MySQLError as error:
        report_database_error(error)


@app.delete("/api/users/{user_id}")
def delete_user(user_id: int) -> dict:
    try:
        with database_cursor() as (connection, cursor):
            cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
            if cursor.rowcount == 0:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND, detail="User not found."
                )
            connection.commit()
            return {"message": "User deleted."}
    except MySQLError as error:
        report_database_error(error)
