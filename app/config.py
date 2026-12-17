"""
Application configuration.

Every setting is read from ENVIRONMENT VARIABLES so that no password or
secret key is ever hard-coded in the source code or committed to GitHub.
Docker Compose passes these values in from the .env file.
"""
import os


class Config:
    # Flask
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")

    # PostgreSQL connection settings
    DB_HOST = os.getenv("DB_HOST", "localhost")       # "db" inside Docker Compose
    DB_PORT = int(os.getenv("DB_PORT", "5432"))
    DB_NAME = os.getenv("POSTGRES_DB", "library_db")
    DB_USER = os.getenv("POSTGRES_USER", "library_user")
    DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "")

    # Business rules
    LOAN_DAYS = int(os.getenv("LOAN_DAYS", "14"))
    MAX_ACTIVE_LOANS = int(os.getenv("MAX_ACTIVE_LOANS", "3"))
