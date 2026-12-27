"""Career recommendation endpoint."""

from __future__ import annotations

from flask import Blueprint, Response, current_app, jsonify, request
from werkzeug.exceptions import BadRequest

from ai_engine.engine.forward_chaining import InferenceError, RuleLoadError
from backend.app.schemas import ValidationError, build_error_response
from backend.app.services import generate_recommendation

recommendation_bp = Blueprint("recommendation", __name__, url_prefix="/api")


@recommendation_bp.post("/recommend")
def recommend_career() -> tuple[Response, int]:
    """Validate student profile JSON and execute Forward Chaining inference."""
    try:
        payload = request.get_json(force=False, silent=False)
    except BadRequest:
        return (
            jsonify(
                build_error_response(
                    code="VALIDATION_ERROR",
                    message="Dữ liệu đầu vào không phải JSON hợp lệ.",
                    details=["Request body phải có Content-Type: application/json và cú pháp JSON đúng."],
                )
            ),
            400,
        )

    try:
        result = generate_recommendation(
            payload=payload,
            rules_path=current_app.config["RULES_PATH"],
        )
        return jsonify(result), 200
    except ValidationError as exc:
        return (
            jsonify(
                build_error_response(
                    code="VALIDATION_ERROR",
                    message="Dữ liệu đầu vào không hợp lệ.",
                    details=exc.details,
                )
            ),
            400,
        )
    except RuleLoadError as exc:
        return (
            jsonify(
                build_error_response(
                    code="RULE_LOAD_ERROR",
                    message="Không thể đọc hoặc phân tích bộ luật tri thức.",
                    details=[str(exc)],
                )
            ),
            500,
        )
    except InferenceError as exc:
        return (
            jsonify(
                build_error_response(
                    code="INFERENCE_ERROR",
                    message="Đã xảy ra lỗi trong quá trình suy diễn.",
                    details=[str(exc)],
                )
            ),
            500,
        )
