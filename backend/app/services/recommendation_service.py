"""Recommendation service bridging the Flask backend and the AI Engine package."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from ai_engine.engine.forward_chaining import run_forward_chaining
from backend.app.schemas import (
    RecommendationResponseSchema,
    build_recommendation_response,
    parse_recommendation_request,
)


def generate_recommendation(
    payload: Any,
    rules_path: Path | str | None = None,
) -> RecommendationResponseSchema:
    """Validate input payload, invoke AI Engine Forward Chaining, and format output.

    Args:
        payload: Raw JSON dictionary received by ``POST /api/recommend``.
        rules_path: Optional path to ``rules.json`` (defaults to ``data/processed/rules.json``).

    Returns:
        Structured response dictionary matching ``RecommendationResponseSchema``.

    Raises:
        ValidationError: If ``payload`` does not match the request schema.
        RuleLoadError: If ``rules.json`` cannot be read or validated.
        InferenceError: If Forward Chaining evaluation fails.
    """
    request_data = parse_recommendation_request(payload)
    facts = request_data.to_facts()
    inference_result = run_forward_chaining(facts=facts, rules_path=rules_path)
    return build_recommendation_response(request_data, inference_result)
