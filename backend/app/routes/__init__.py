"""API route blueprints for the Career Guidance backend."""

from backend.app.routes.health import health_bp
from backend.app.routes.recommendation import recommendation_bp

__all__ = ["health_bp", "recommendation_bp"]
