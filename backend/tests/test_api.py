"""API tests for GET /api/health and POST /api/recommend."""

from __future__ import annotations

from pathlib import Path

import pytest
from flask.testing import FlaskClient

from ai_engine.engine.forward_chaining import InferenceError
from backend.app import create_app


@pytest.fixture()
def client() -> FlaskClient:
    """Create a Flask test client using the default project rules.json."""
    app = create_app({"TESTING": True})
    return app.test_client()


def test_health_endpoint_returns_ok_and_cors_header(client: FlaskClient) -> None:
    """GET /api/health returns HTTP 200, expected JSON, and CORS header for Vite origin."""
    response = client.get(
        "/api/health",
        headers={"Origin": "http://localhost:5173"},
    )
    assert response.status_code == 200
    assert response.get_json() == {
        "status": "ok",
        "service": "career-guidance-backend",
    }
    assert response.headers.get("Access-Control-Allow-Origin") == "http://localhost:5173"


def test_recommend_endpoint_two_tier_success(client: FlaskClient) -> None:
    """POST /api/recommend executes 2-tier Forward Chaining and returns trace."""
    payload = {
        "student_name": "Nguyen Van A",
        "scores": {
            "math": 8.5,
            "informatics": 9.0,
            "physics": 7.5,
            "literature": 6.5,
            "english": 7.5,
        },
        "interests": ["technology", "programming"],
        "personality": "analytical",
    }
    response = client.post("/api/recommend", json=payload)

    assert response.status_code == 200
    body = response.get_json()
    assert body["status"] == "ok"
    assert body["student_name"] == "Nguyen Van A"
    assert body["derived_facts"]["logical_thinking"] == "high"
    assert body["derived_facts"]["career_group"] == "IT"
    assert len(body["recommendations"]) == 1
    assert body["recommendations"][0]["career_group"] == "IT"
    assert [step["rule_id"] for step in body["explanation_trace"]] == ["R001", "R002"]
    assert "luật mẫu" in body["note"].lower()


def test_recommend_endpoint_rejects_invalid_scores(client: FlaskClient) -> None:
    """Out-of-range scores return HTTP 400 with VALIDATION_ERROR."""
    payload = {
        "scores": {"math": 11.5, "informatics": -1},
        "interests": ["technology"],
    }
    response = client.post("/api/recommend", json=payload)

    assert response.status_code == 400
    body = response.get_json()
    assert body["status"] == "error"
    assert body["error"]["code"] == "VALIDATION_ERROR"
    assert len(body["error"]["details"]) == 2


def test_recommend_endpoint_rejects_malformed_json(client: FlaskClient) -> None:
    """Malformed JSON request body returns HTTP 400 with VALIDATION_ERROR."""
    response = client.post(
        "/api/recommend",
        data="{invalid json",
        content_type="application/json",
    )

    assert response.status_code == 400
    body = response.get_json()
    assert body["status"] == "error"
    assert body["error"]["code"] == "VALIDATION_ERROR"


def test_recommend_endpoint_handles_rule_load_error(tmp_path: Path) -> None:
    """Corrupted or missing rules.json returns HTTP 500 with RULE_LOAD_ERROR."""
    broken_rules = tmp_path / "broken_rules.json"
    broken_rules.write_text("{broken", encoding="utf-8")

    app = create_app({"TESTING": True, "RULES_PATH": broken_rules})
    test_client = app.test_client()

    response = test_client.post(
        "/api/recommend",
        json={"scores": {"math": 8.0, "informatics": 8.0}, "interests": ["technology"]},
    )

    assert response.status_code == 500
    body = response.get_json()
    assert body["status"] == "error"
    assert body["error"]["code"] == "RULE_LOAD_ERROR"


def test_recommend_endpoint_handles_inference_error(
    client: FlaskClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """InferenceError raised by the AI Engine returns HTTP 500 with INFERENCE_ERROR."""

    def _raise_inference_error(*args: object, **kwargs: object) -> dict[str, object]:
        raise InferenceError("Lỗi giả lập trong quá trình suy diễn.")

    monkeypatch.setattr(
        "backend.app.services.recommendation_service.run_forward_chaining",
        _raise_inference_error,
    )

    response = client.post(
        "/api/recommend",
        json={"scores": {"math": 8.0, "informatics": 8.0}, "interests": ["technology"]},
    )

    assert response.status_code == 500
    body = response.get_json()
    assert body["status"] == "error"
    assert body["error"]["code"] == "INFERENCE_ERROR"
    assert "Lỗi giả lập" in body["error"]["details"][0]
