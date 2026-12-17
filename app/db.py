"""
Database connection helper.

Only the repositories use this module. Controllers and services never
open a connection or write SQL themselves.
"""
import time

import psycopg2
import psycopg2.extras
from flask import current_app, g


def get_connection():
    """Return one connection per HTTP request (stored on Flask's `g`)."""
    if "db_conn" not in g:
        cfg = current_app.config
        g.db_conn = psycopg2.connect(
            host=cfg["DB_HOST"],
            port=cfg["DB_PORT"],
            dbname=cfg["DB_NAME"],
            user=cfg["DB_USER"],
            password=cfg["DB_PASSWORD"],
            cursor_factory=psycopg2.extras.RealDictCursor,
        )
    return g.db_conn


def close_connection(_exc=None):
    conn = g.pop("db_conn", None)
    if conn is not None:
        conn.close()


def wait_for_database(cfg, retries=10, delay=2):
    """Retry on startup in case the database container is still booting."""
    for attempt in range(1, retries + 1):
        try:
            conn = psycopg2.connect(
                host=cfg["DB_HOST"], port=cfg["DB_PORT"], dbname=cfg["DB_NAME"],
                user=cfg["DB_USER"], password=cfg["DB_PASSWORD"],
            )
            conn.close()
            print(f"[startup] Connected to PostgreSQL at {cfg['DB_HOST']}:{cfg['DB_PORT']}")
            return True
        except psycopg2.OperationalError:
            print(f"[startup] Database not ready (attempt {attempt}/{retries}), retrying in {delay}s...")
            time.sleep(delay)
    return False
