"""Typed schemas and input validation matching the shared Frontend/Backend API contract."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Mapping, TypedDict

SAMPLE_RULE_DISCLAIMER: str = (
    "Kết quả được suy diễn từ bộ luật mẫu v1.0 (3 luật minh họa kỹ thuật) trong "
    "data/processed/rules.json, chưa phải bộ tri thức hướng nghiệp khoa học đã kiểm chứng."
)


class ValidationError(Exception):
    """Raised when incoming API payload violates the request schema."""

    def __init__(self, details: list[str]) -> None:
        super().__init__("; ".join(details))
        self.details = details


class MatchedConditionSchema(TypedDict):
    """Condition evaluated to True during inference along with actual fact value."""

    fact: str
    op: str
    value: Any
    actual: Any


class RuleConclusionSchema(TypedDict):
    """Conclusion produced when a rule fires."""

    fact: str
    value: Any


class ExplanationStepSchema(TypedDict):
    """One step in the Forward Chaining explanation trace."""

    step: int
    rule_id: str
    rule_name: str
    matched_conditions: list[MatchedConditionSchema]
    conclusion: RuleConclusionSchema
    priority: int
    confidence: float
    message: str


class CareerRecommendationSchema(TypedDict):
    """One career group recommendation derived by the inference engine."""

    career_group: str
    rule_id: str
    rule_name: str
    priority: int
    confidence: float
    description: str


class RecommendationResponseSchema(TypedDict):
    """JSON response body for ``POST /api/recommend`` (HTTP 200)."""

    status: str
    student_name: str | None
    input_facts: dict[str, Any]
    derived_facts: dict[str, Any]
    recommendations: list[CareerRecommendationSchema]
    explanation_trace: list[ExplanationStepSchema]
    note: str


class ErrorDetailSchema(TypedDict):
    """Error metadata object returned on HTTP 4xx/5xx responses."""

    code: str
    message: str
    details: list[str]


class ErrorResponseSchema(TypedDict):
    """Standard JSON error envelope for API error responses."""

    status: str
    error: ErrorDetailSchema


@dataclass(frozen=True)
class RecommendationRequest:
    """Validated request payload for ``POST /api/recommend``."""

    scores: dict[str, float]
    interests: list[str]
    student_name: str | None = None
    personality: str | None = None

    def to_facts(self) -> dict[str, Any]:
        """Convert validated student input into a flat facts dictionary for AI Engine."""
        facts: dict[str, Any] = dict(self.scores)
        facts["interests"] = list(self.interests)
        if self.personality:
            facts["personality"] = self.personality
        return facts


def _is_valid_score(value: Any) -> bool:
    """Return True if value is a finite int/float (excluding bool) in [0.0, 10.0]."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    numeric = float(value)
    return math.isfinite(numeric) and 0.0 <= numeric <= 10.0


def parse_recommendation_request(payload: Any) -> RecommendationRequest:
    """Validate raw JSON payload and construct a ``RecommendationRequest``.

    Args:
        payload: Deserialized JSON request body.

    Returns:
        Validated ``RecommendationRequest`` instance.

    Raises:
        ValidationError: If required fields are missing or violate type/range constraints.
    """
    if not isinstance(payload, Mapping):
        raise ValidationError(["Request body phải là một đối tượng JSON."])

    errors: list[str] = []

    raw_scores = payload.get("scores")
    parsed_scores: dict[str, float] = {}
    if not isinstance(raw_scores, Mapping) or not raw_scores:
        errors.append("Trường 'scores' là bắt buộc và phải là đối tượng chứa điểm các môn.")
    else:
        for subject, score in raw_scores.items():
            if not isinstance(subject, str) or not subject.strip():
                errors.append("Tên môn học trong 'scores' phải là chuỗi không rỗng.")
                continue
            if not _is_valid_score(score):
                errors.append(
                    f"Điểm môn '{subject}' phải là số hợp lệ trong khoảng từ 0 đến 10."
                )
                continue
            parsed_scores[subject.strip().lower()] = float(score)

    raw_interests = payload.get("interests")
    parsed_interests: list[str] = []
    if not isinstance(raw_interests, list):
        errors.append("Trường 'interests' là bắt buộc và phải là danh sách chuỗi.")
    else:
        for idx, item in enumerate(raw_interests):
            if not isinstance(item, str) or not item.strip():
                errors.append(f"Phần tử interests[{idx}] phải là chuỗi không rỗng.")
            else:
                parsed_interests.append(item.strip().lower())

    raw_student_name = payload.get("student_name")
    student_name: str | None = None
    if raw_student_name is not None:
        if not isinstance(raw_student_name, str):
            errors.append("Trường 'student_name' phải là chuỗi ký tự.")
        else:
            cleaned_name = raw_student_name.strip()
            student_name = cleaned_name or None

    raw_personality = payload.get("personality")
    personality: str | None = None
    if raw_personality is not None:
        if not isinstance(raw_personality, str):
            errors.append("Trường 'personality' phải là chuỗi ký tự.")
        else:
            cleaned_personality = raw_personality.strip().lower()
            personality = cleaned_personality or None

    if errors:
        raise ValidationError(errors)

    return RecommendationRequest(
        scores=parsed_scores,
        interests=parsed_interests,
        student_name=student_name,
        personality=personality,
    )


def build_recommendation_response(
    request_data: RecommendationRequest,
    inference_result: Mapping[str, Any],
) -> RecommendationResponseSchema:
    """Build the standardized HTTP 200 response payload for ``POST /api/recommend``."""
    return {
        "status": "ok",
        "student_name": request_data.student_name,
        "input_facts": dict(inference_result["input_facts"]),
        "derived_facts": dict(inference_result["derived_facts"]),
        "recommendations": list(inference_result["recommendations"]),
        "explanation_trace": list(inference_result["explanation_trace"]),
        "note": SAMPLE_RULE_DISCLAIMER,
    }


def build_error_response(
    code: str,
    message: str,
    details: list[str] | None = None,
) -> ErrorResponseSchema:
    """Build the standardized JSON error envelope."""
    return {
        "status": "error",
        "error": {
            "code": code,
            "message": message,
            "details": details or [],
        },
    }
