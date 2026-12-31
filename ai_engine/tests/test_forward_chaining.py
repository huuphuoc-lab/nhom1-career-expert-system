"""Tests for two-tier Forward Chaining inference and condition evaluation."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from ai_engine.engine.forward_chaining import (
    ForwardChainingEngine,
    InferenceError,
    evaluate_condition,
    run_forward_chaining,
)


def test_two_tier_forward_chaining_derives_it_career() -> None:
    """Tier 1 derives logical_thinking=high, which activates Tier 2 career_group=IT."""
    facts = {
        "math": 8.5,
        "informatics": 9.0,
        "interests": ["technology"],
    }
    result = run_forward_chaining(facts)

    assert result["derived_facts"]["logical_thinking"] == "high"
    assert result["derived_facts"]["career_group"] == "IT"
    assert len(result["recommendations"]) == 1
    assert result["recommendations"][0]["career_group"] == "IT"
    assert result["recommendations"][0]["rule_id"] == "R002"

    fired_ids = [step["rule_id"] for step in result["explanation_trace"]]
    assert fired_ids == ["R001", "R002"]


def test_tier2_does_not_fire_when_tier1_unmet() -> None:
    """Without math >= 8 and informatics >= 8, neither Tier 1 nor Tier 2 fires."""
    facts = {
        "math": 7.0,
        "informatics": 9.0,
        "interests": ["technology"],
    }
    result = run_forward_chaining(facts)

    assert result["derived_facts"] == {}
    assert result["recommendations"] == []
    assert result["explanation_trace"] == []


def test_multiple_tier2_rules_fire_in_priority_order() -> None:
    """When both R002 (priority 20) and R003 (priority 15) match, R002 fires first."""
    facts = {
        "math": 8.5,
        "informatics": 8.0,
        "interests": ["business", "technology"],
    }
    result = run_forward_chaining(facts)

    fired_ids = [step["rule_id"] for step in result["explanation_trace"]]
    assert fired_ids == ["R001", "R002", "R003"]

    recommended_groups = [rec["career_group"] for rec in result["recommendations"]]
    assert recommended_groups == ["IT", "Business Analytics"]


def test_less_than_or_equal_operator_supported(tmp_path: Path) -> None:
    """Custom rules using '<=' evaluate properly during Forward Chaining."""
    custom_rules = [
        {
            "id": "T001",
            "name": "Test LTE Rule",
            "conditions": [{"fact": "math", "op": "<=", "value": 5.0}],
            "conclusion": {"fact": "needs_math_support", "value": True},
            "priority": 10,
            "confidence": 0.9,
            "description": "Synthetic test rule for <= operator",
        }
    ]
    rules_file = tmp_path / "lte_rules.json"
    rules_file.write_text(json.dumps(custom_rules), encoding="utf-8")

    result = run_forward_chaining({"math": 4.5}, rules_path=rules_file)
    assert result["derived_facts"]["needs_math_support"] is True


def test_evaluate_condition_invalid_operator_raises_inference_error() -> None:
    """Direct evaluation of an unsupported operator raises InferenceError."""
    condition = {"fact": "math", "op": "!=", "value": 8}
    facts = {"math": 9}

    with pytest.raises(InferenceError, match="Toán tử không được hỗ trợ"):
        evaluate_condition(condition, facts)


def test_engine_raises_inference_error_on_non_numeric_comparison() -> None:
    """Comparing a non-numeric fact with '>=' raises InferenceError."""
    engine = ForwardChainingEngine()
    with pytest.raises(InferenceError, match="yêu cầu giá trị số"):
        engine.infer({"math": "high", "informatics": 9.0})
