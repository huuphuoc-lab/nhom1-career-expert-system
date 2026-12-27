"""Business logic services connecting Flask routes to the AI Engine."""

from backend.app.services.recommendation_service import generate_recommendation

__all__ = ["generate_recommendation"]
