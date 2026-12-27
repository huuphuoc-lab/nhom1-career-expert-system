"""Flask application factory for the Career Guidance backend."""

from __future__ import annotations

from typing import Any, Mapping

from flask import Flask
from flask_cors import CORS

from backend.app.routes import health_bp, recommendation_bp
from backend.config import Config


def create_app(config_override: Mapping[str, Any] | None = None) -> Flask:
    """Create and configure the Flask application instance.

    Args:
        config_override: Optional mapping of config keys to override defaults
            (primarily used in automated tests).

    Returns:
        Configured ``Flask`` application.
    """
    app = Flask(__name__)
    app.config.from_object(Config)
    if config_override:
        app.config.update(config_override)

    app.json.ensure_ascii = False

    CORS(
        app,
        resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}},
    )

    app.register_blueprint(health_bp)
    app.register_blueprint(recommendation_bp)

    return app
