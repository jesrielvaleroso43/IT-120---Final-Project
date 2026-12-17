"""CONTROLLER for the dashboard and the health check."""
import socket

from flask import Blueprint, current_app, jsonify, render_template

from app.db import get_connection
from app.services import get_library_service

bp = Blueprint("main", __name__)


@bp.route("/")
def dashboard():
    stats = get_library_service().dashboard_stats()
    return render_template("dashboard.html", stats=stats)


@bp.route("/health")
def health():
    """
    Proves the web container can reach the database container.
    Used in the demo and by the Docker HEALTHCHECK.
    """
    try:
        with get_connection().cursor() as cur:
            cur.execute("SELECT version() AS v")
            version = cur.fetchone()["v"]
        return jsonify(
            status="ok",
            web_container=socket.gethostname(),
            database_host=current_app.config["DB_HOST"],
            database="connected",
            postgres_version=version.split(",")[0],
        )
    except Exception as e:  # noqa: BLE001
        return jsonify(status="error", database="unreachable", detail=str(e)), 503
