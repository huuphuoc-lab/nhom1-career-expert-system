
"""Explanation Trace formatting utilities for Forward Chaining inference."""

from __future__ import annotations

from typing import Any, Mapping, Sequence


def _format_value(value: Any) -> str:
    """Format a fact or condition value into a readable string."""
    if isinstance(value, list):
        return "[" + ", ".join(str(item) for item in value) + "]"
    return str(value)


def _format_cf(value: Any) -> str:
    """Format a certainty factor with four decimal places."""
    return f"{float(value):.4f}"


def format_step_message(
    step: int,
    rule: Mapping[str, Any],
    matched_conditions: Sequence[Mapping[str, Any]],
    cf_premise: float | None = None,
    cf_conclusion: float | None = None,
    cf_combined: float | None = None,
) -> str:
    """Create a human-readable Vietnamese explanation for one fired rule."""
    condition_parts = [
        (
            f"{cond['fact']} {cond['op']} {_format_value(cond['value'])} "
            f"(thực tế: {_format_value(cond['actual'])})"
        )
        for cond in matched_conditions
    ]

    conditions_text = " VÀ ".join(condition_parts)
    conclusion = rule["conclusion"]

    message = (
        f"Bước {step} [{rule['id']} - {rule['name']}]: "
        f"Thỏa ({conditions_text}) => Suy ra "
        f"{conclusion['fact']} = {_format_value(conclusion['value'])} "
        f"(priority={rule['priority']}, confidence={rule['confidence']})."
    )

    if cf_premise is not None and cf_conclusion is not None:
        message += (
            f" CF điều kiện={_format_cf(cf_premise)},"
            f" CF kết luận={_format_cf(cf_conclusion)}."
        )

    if cf_combined is not None:
        message += f" CF sau kết hợp={_format_cf(cf_combined)}."

    return message


def build_explanation_step(
    step: int,
    rule: Mapping[str, Any],
    matched_conditions: list[dict[str, Any]],
    cf_premise: float | None = None,
    cf_conclusion: float | None = None,
    cf_combined: float | None = None,
) -> dict[str, Any]:
    """Build a structured explanation trace entry."""
    result = {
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
    }

    if cf_premise is not None:
        result["cf_premise"] = cf_premise

    if cf_conclusion is not None:
        result["cf_conclusion"] = cf_conclusion

    if cf_combined is not None:
        result["cf_combined"] = cf_combined

    result["message"] = format_step_message(
        step=step,
        rule=rule,
        matched_conditions=matched_conditions,
        cf_premise=cf_premise,
        cf_conclusion=cf_conclusion,
        cf_combined=cf_combined,
    )

    return result


def format_explanation_trace(
    trace: Sequence[Mapping[str, Any]],
) -> list[str]:
    """Format an entire explanation trace into readable messages."""
    if not trace:
        return ["Không có luật nào được kích hoạt với dữ kiện đầu vào hiện tại."]

    return [str(entry["message"]) for entry in trace]
