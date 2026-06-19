"""Flask application factory (ADR-001).

Creates and configures the Flask app, wires up the SQLite database (ADR-002)
and registers the authentication blueprint.
"""
import os

from flask import Flask
from dotenv import load_dotenv

from config import config_by_name
from app.db import init_app as init_db

load_dotenv()


def create_app(config_name=None):
    """Application factory.

    :param config_name: one of 'development', 'testing', 'production'.
    """
    config_name = config_name or os.environ.get("FLASK_ENV", "development")

    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_by_name.get(config_name, config_by_name["development"]))

    # Ensure the instance folder (where the SQLite file lives) exists.
    os.makedirs(os.path.dirname(app.config["DATABASE"]), exist_ok=True)

    # Register database lifecycle handlers + CLI command.
    init_db(app)

    # Register blueprints.
    from app.routes.auth import auth_bp

    app.register_blueprint(auth_bp)

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=8000)