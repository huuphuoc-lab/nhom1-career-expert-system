"""Tests for Explanation Trace generation and formatting."""

from __future__ import annotations

from ai_engine.engine.explanation import format_explanation_trace
from ai_engine.engine.forward_chaining import run_forward_chaining


def test_explanation_trace_contains_two_ordered_steps_with_actual_values() -> None:
    """Two-tier inference records both steps with matched actual values and messages."""
    result = run_forward_chaining(
        {
            "math": 9.0,
            "informatics": 8.5,
            "interests": ["programming"],
        }
    )
    trace = result["explanation_trace"]

    assert len(trace) == 2

    step_1 = trace[0]
    assert step_1["step"] == 1
    assert step_1["rule_id"] == "R001"
    assert step_1["conclusion"] == {"fact": "logical_thinking", "value": "high"}
    assert step_1["matched_conditions"][0]["actual"] == 9.0
    assert step_1["matched_conditions"][1]["actual"] == 8.5
    assert "R001" in step_1["message"]
    assert "logical_thinking = high" in step_1["message"]

    step_2 = trace[1]
    assert step_2["step"] == 2
    assert step_2["rule_id"] == "R002"
    assert step_2["conclusion"] == {"fact": "career_group", "value": "IT"}
    assert step_2["matched_conditions"][0]["actual"] == "high"
    assert "R002" in step_2["message"]
    assert "career_group = IT" in step_2["message"]

    formatted = format_explanation_trace(trace)
    assert len(formatted) == 2
    assert formatted[0] == step_1["message"]
    assert formatted[1] == step_2["message"]


def test_format_empty_explanation_trace() -> None:
    """Empty explanation trace formats into a clear informational message."""
    messages = format_explanation_trace([])
    assert len(messages) == 1
    assert "Không có luật nào" in messages[0]
