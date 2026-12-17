"""Entry point used by Gunicorn inside the Docker container (and for local runs)."""
from app import create_app
from app.db import wait_for_database

app = create_app()
wait_for_database(app.config)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
