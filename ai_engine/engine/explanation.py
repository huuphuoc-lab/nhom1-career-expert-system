"""Explanation Trace formatting utilities for Forward Chaining inference."""

from __future__ import annotations

from typing import Any, Mapping, Sequence


def _format_value(value: Any) -> str:
    """Format a fact or condition value into a readable string."""
    if isinstance(value, list):
        return "[" + ", ".join(str(item) for item in value) + "]"
    return str(value)


def format_step_message(
    step: int,
    rule: Mapping[str, Any],
    matched_conditions: Sequence[Mapping[str, Any]],
) -> str:
    """Create a human-readable explanation string for one fired rule.

    Args:
        step: 1-based inference step index.
        rule: The rule that fired.
        matched_conditions: List of conditions with their observed ``actual`` values.

    Returns:
        A concise Vietnamese explanation sentence describing why the rule fired.
    """
    condition_parts = [
        (
            f"{cond['fact']} {cond['op']} {_format_value(cond['value'])} "
            f"(thực tế: {_format_value(cond['actual'])})"
        )
        for cond in matched_conditions
    ]
    conditions_text = " VÀ ".join(condition_parts)
    conclusion = rule["conclusion"]
    return (
        f"Bước {step} [{rule['id']} - {rule['name']}]: "
        f"Thỏa ({conditions_text}) => Suy ra "
        f"{conclusion['fact']} = {_format_value(conclusion['value'])} "
        f"(priority={rule['priority']}, confidence={rule['confidence']})."
    )


def build_explanation_step(
    step: int,
    rule: Mapping[str, Any],
    matched_conditions: list[dict[str, Any]],
) -> dict[str, Any]:
    """Build a structured explanation trace entry matching the API contract.

    Args:
        step: 1-based inference step index.
        rule: The rule that fired.
        matched_conditions: Conditions evaluated to True along with actual values.

    Returns:
        Dictionary representing one step in ``explanation_trace``.
    """
    return {
        "step": step,
        "rule_id": str(rule["id"]),
        "rule_name": str(rule["name"]),
        "matched_conditions": matched_conditions,
        "conclusion": {
            "fact": str(rule["conclusion"]["fact"]),
            "value": rule["conclusion"]["value"],
        },
        "priority": int(rule["priority"]),
        "confidence": float(rule["confidence"]),
        "message": format_step_message(step, rule, matched_conditions),
    }


def format_explanation_trace(trace: Sequence[Mapping[str, Any]]) -> list[str]:
    """Format an entire explanation trace into a list of readable messages.

    Args:
        trace: Ordered sequence of explanation step dictionaries.

    Returns:
        List of formatted step messages; returns an empty-trace notice if none fired.
    """
    if not trace:
        return ["Không có luật nào được kích hoạt với dữ kiện đầu vào hiện tại."]
    return [str(entry["message"]) for entry in trace]
