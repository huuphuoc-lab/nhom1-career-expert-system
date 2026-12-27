"""Health check endpoint."""

from __future__ import annotations

from flask import Blueprint, Response, current_app, jsonify

health_bp = Blueprint("health", __name__, url_prefix="/api")


@health_bp.get("/health")
def health_check() -> tuple[Response, int]:
    """Return service liveness metadata."""
    return (
        jsonify(
            {
                "status": "ok",
                "service": current_app.config["SERVICE_NAME"],
            }
        ),
        200,
    )
