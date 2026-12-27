"""Forward Chaining inference engine driven purely by JSON rules.

Rules are loaded from ``data/processed/rules.json`` (resolved via ``pathlib.Path``
relative to this source file) and never hardcoded in Python.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping, Sequence

from ai_engine.engine.conflict_resolution import select_rule
from ai_engine.engine.explanation import build_explanation_step

PROJECT_ROOT: Path = Path(__file__).resolve().parents[2]
DEFAULT_RULES_PATH: Path = PROJECT_ROOT / "data" / "processed" / "rules.json"
SUPPORTED_OPERATORS: frozenset[str] = frozenset({">=", "<=", "==", "in"})


class RuleLoadError(Exception):
    """Raised when rules JSON cannot be read, parsed, or validated."""


class InferenceError(Exception):
    """Raised when an error occurs while evaluating conditions or running inference."""


def _is_number(value: Any) -> bool:
    """Return True if value is an int or float (excluding bool)."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _validate_rule(rule: Any, index: int, seen_ids: set[str]) -> dict[str, Any]:
    """Validate a single rule dictionary loaded from JSON."""
    if not isinstance(rule, dict):
        raise RuleLoadError(f"Luật ở vị trí {index} phải là đối tượng JSON.")

    required_keys = {
        "id",
        "name",
        "conditions",
        "conclusion",
        "priority",
        "confidence",
        "description",
    }
    missing = required_keys - set(rule.keys())
    if missing:
        raise RuleLoadError(
            f"Luật ở vị trí {index} thiếu các trường bắt buộc: {sorted(missing)}."
        )

    rule_id = rule["id"]
    if not isinstance(rule_id, str) or not rule_id.strip():
        raise RuleLoadError(f"Luật ở vị trí {index} có trường 'id' không hợp lệ.")
    if rule_id in seen_ids:
        raise RuleLoadError(f"Trùng mã luật '{rule_id}' trong tệp luật.")
    seen_ids.add(rule_id)

    if not isinstance(rule["name"], str) or not rule["name"].strip():
        raise RuleLoadError(f"Luật '{rule_id}' có trường 'name' không hợp lệ.")
    if not isinstance(rule["description"], str):
        raise RuleLoadError(f"Luật '{rule_id}' có trường 'description' không hợp lệ.")

    priority = rule["priority"]
    if not isinstance(priority, int) or isinstance(priority, bool):
        raise RuleLoadError(f"Luật '{rule_id}' phải có 'priority' là số nguyên.")

    confidence = rule["confidence"]
    if not _is_number(confidence) or not (0.0 <= float(confidence) <= 1.0):
        raise RuleLoadError(
            f"Luật '{rule_id}' phải có 'confidence' trong khoảng [0.0, 1.0]."
        )

    conditions = rule["conditions"]
    if not isinstance(conditions, list) or not conditions:
        raise RuleLoadError(
            f"Luật '{rule_id}' phải có 'conditions' là mảng không rỗng."
        )
    for cond_idx, cond in enumerate(conditions):
        if not isinstance(cond, dict):
            raise RuleLoadError(
                f"Điều kiện #{cond_idx} của luật '{rule_id}' phải là đối tượng JSON."
            )
        for key in ("fact", "op", "value"):
            if key not in cond:
                raise RuleLoadError(
                    f"Điều kiện #{cond_idx} của luật '{rule_id}' thiếu trường '{key}'."
                )
        if not isinstance(cond["fact"], str) or not cond["fact"].strip():
            raise RuleLoadError(
                f"Điều kiện #{cond_idx} của luật '{rule_id}' có 'fact' không hợp lệ."
            )
        if cond["op"] not in SUPPORTED_OPERATORS:
            raise RuleLoadError(
                f"Điều kiện #{cond_idx} của luật '{rule_id}' dùng toán tử không hỗ trợ: "
                f"'{cond['op']}'. Hỗ trợ: {sorted(SUPPORTED_OPERATORS)}."
            )

    conclusion = rule["conclusion"]
    if not isinstance(conclusion, dict) or "fact" not in conclusion or "value" not in conclusion:
        raise RuleLoadError(
            f"Luật '{rule_id}' phải có 'conclusion' chứa 'fact' và 'value'."
        )
    if not isinstance(conclusion["fact"], str) or not conclusion["fact"].strip():
        raise RuleLoadError(f"Luật '{rule_id}' có 'conclusion.fact' không hợp lệ.")

    return dict(rule)


def load_rules(rules_path: Path | str | None = None) -> list[dict[str, Any]]:
    """Load and validate IF-THEN rules from a JSON file.

    Args:
        rules_path: Optional path to a JSON file. Defaults to
            ``data/processed/rules.json`` resolved relative to project source code.

    Returns:
        List of validated rule dictionaries.

    Raises:
        RuleLoadError: If the file is missing, unreadable, invalid JSON, or fails validation.
    """
    path = Path(rules_path) if rules_path is not None else DEFAULT_RULES_PATH
    if not path.is_file():
        raise RuleLoadError(f"Không tìm thấy tệp luật tại: {path}")

    try:
        raw_text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise RuleLoadError(f"Không thể đọc tệp luật '{path}': {exc}") from exc

    try:
        raw_data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise RuleLoadError(f"Tệp luật '{path}' không phải JSON hợp lệ: {exc}") from exc

    if not isinstance(raw_data, list):
        raise RuleLoadError(f"Tệp luật '{path}' phải chứa một mảng JSON các luật.")

    seen_ids: set[str] = set()
    return [_validate_rule(item, idx, seen_ids) for idx, item in enumerate(raw_data)]


def evaluate_condition(condition: Mapping[str, Any], facts: Mapping[str, Any]) -> bool:
    """Evaluate a single rule condition against the current working memory.

    Args:
        condition: Dictionary with keys ``fact``, ``op``, and ``value``.
        facts: Current working memory mapping fact names to values.

    Returns:
        ``True`` if the condition holds, ``False`` otherwise.

    Raises:
        InferenceError: If the operator is unsupported or operand types are incompatible.
    """
    fact_name = condition["fact"]
    if fact_name not in facts:
        return False

    actual = facts[fact_name]
    op = condition["op"]
    expected = condition["value"]

    if op == ">=":
        if not (_is_number(actual) and _is_number(expected)):
            raise InferenceError(
                f"Toán tử '>=' yêu cầu giá trị số cho '{fact_name}', nhận được "
                f"actual={actual!r}, expected={expected!r}."
            )
        return float(actual) >= float(expected)

    if op == "<=":
        if not (_is_number(actual) and _is_number(expected)):
            raise InferenceError(
                f"Toán tử '<=' yêu cầu giá trị số cho '{fact_name}', nhận được "
                f"actual={actual!r}, expected={expected!r}."
            )
        return float(actual) <= float(expected)

    if op == "==":
        return actual == expected

    if op == "in":
        if isinstance(expected, (list, tuple, set)):
            if isinstance(actual, (list, tuple, set)):
                return any(item in expected for item in actual)
            return actual in expected
        if isinstance(actual, (list, tuple, set)):
            return expected in actual
        raise InferenceError(
            f"Toán tử 'in' cho '{fact_name}' yêu cầu danh sách ở giá trị điều kiện "
            f"hoặc dữ kiện đầu vào."
        )

    raise InferenceError(f"Toán tử không được hỗ trợ trong suy diễn: {op!r}.")


class ForwardChainingEngine:
    """Data-driven Forward Chaining engine supporting multi-tier inference."""

    def __init__(
        self,
        rules_path: Path | str | None = None,
        rules: Sequence[dict[str, Any]] | None = None,
    ) -> None:
        """Initialize the engine from either a JSON file path or pre-loaded rules.

        Args:
            rules_path: Optional path to ``rules.json``. Defaults to ``DEFAULT_RULES_PATH``.
            rules: Optional in-memory rules list (useful for unit testing).
        """
        self.rules_path: Path = Path(rules_path) if rules_path is not None else DEFAULT_RULES_PATH
        self.rules: list[dict[str, Any]] = (
            list(rules) if rules is not None else load_rules(self.rules_path)
        )

    def infer(self, initial_facts: Mapping[str, Any]) -> dict[str, Any]:
        """Run iterative Forward Chaining until no new rules can fire.

        Conclusions of earlier rules are inserted into working memory so they can
        activate downstream (Tier 2+) rules on subsequent cycles.

        Args:
            initial_facts: Initial student facts (scores, interests, personality, etc.).

        Returns:
            Dictionary containing ``input_facts``, ``derived_facts``,
            ``recommendations``, and ``explanation_trace``.
        """
        if not isinstance(initial_facts, Mapping):
            raise InferenceError("Dữ kiện đầu vào (facts) phải là ánh xạ dạng key-value.")

        working_memory: dict[str, Any] = dict(initial_facts)
        derived_facts: dict[str, Any] = {}
        fired_rule_ids: set[str] = set()
        recommendations: list[dict[str, Any]] = []
        seen_career_groups: set[str] = set()
        explanation_trace: list[dict[str, Any]] = []

        max_cycles = len(self.rules) + 1
        for _ in range(max_cycles):
            conflict_set: list[dict[str, Any]] = []
            for rule in self.rules:
                if rule["id"] in fired_rule_ids:
                    continue
                if all(evaluate_condition(cond, working_memory) for cond in rule["conditions"]):
                    conflict_set.append(rule)

            if not conflict_set:
                break

            winning_rule = select_rule(conflict_set)
            if winning_rule is None:
                break

            matched_conditions = [
                {
                    "fact": str(cond["fact"]),
                    "op": str(cond["op"]),
                    "value": cond["value"],
                    "actual": working_memory[cond["fact"]],
                }
                for cond in winning_rule["conditions"]
            ]

            conclusion_fact = str(winning_rule["conclusion"]["fact"])
            conclusion_value = winning_rule["conclusion"]["value"]

            # Keep the highest-priority career_group in working_memory/derived_facts
            # while still recording all distinct recommended career groups in order.
            if conclusion_fact == "career_group":
                working_memory.setdefault(conclusion_fact, conclusion_value)
                derived_facts.setdefault(conclusion_fact, conclusion_value)
                career_label = str(conclusion_value)
                if career_label not in seen_career_groups:
                    seen_career_groups.add(career_label)
                    recommendations.append(
                        {
                            "career_group": career_label,
                            "rule_id": str(winning_rule["id"]),
                            "rule_name": str(winning_rule["name"]),
                            "priority": int(winning_rule["priority"]),
                            "confidence": float(winning_rule["confidence"]),
                            "description": str(winning_rule["description"]),
                        }
                    )
            else:
                working_memory[conclusion_fact] = conclusion_value
                derived_facts[conclusion_fact] = conclusion_value

            explanation_trace.append(
                build_explanation_step(
                    step=len(explanation_trace) + 1,
                    rule=winning_rule,
                    matched_conditions=matched_conditions,
                )
            )
            fired_rule_ids.add(str(winning_rule["id"]))

        return {
            "input_facts": dict(initial_facts),
            "derived_facts": derived_facts,
            "recommendations": recommendations,
            "explanation_trace": explanation_trace,
        }


def run_forward_chaining(
    facts: Mapping[str, Any],
    rules_path: Path | str | None = None,
) -> dict[str, Any]:
    """Convenience function to load rules and execute Forward Chaining inference.

    Args:
        facts: Input student facts dictionary.
        rules_path: Optional path to rules JSON file (defaults to ``data/processed/rules.json``).

    Returns:
        Inference result containing ``input_facts``, ``derived_facts``,
        ``recommendations``, and ``explanation_trace``.
    """
    engine = ForwardChainingEngine(rules_path=rules_path)
    return engine.infer(facts)
