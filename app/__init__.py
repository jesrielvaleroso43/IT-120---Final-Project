"""
Application factory: creates the Flask app and registers the controllers.
"""
import socket

from flask import Flask

from app.config import Config
from app.db import close_connection


def create_app(config_class=Config) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_class)

    from app.controllers import books, loans, main, members

    app.register_blueprint(main.bp)
    app.register_blueprint(books.bp)
    app.register_blueprint(members.bp)
    app.register_blueprint(loans.bp)

    app.teardown_appcontext(close_connection)

    @app.context_processor
    def inject_container_info():
        # Shown in the footer: proves which container served the page.
        return {"container_id": socket.gethostname(), "db_host": app.config["DB_HOST"]}

    return app
