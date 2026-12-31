
"""Forward Chaining inference engine driven purely by JSON rules."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping, Sequence

from ai_engine.engine.conflict_resolution import select_rule
from ai_engine.engine.explanation import build_explanation_step

PROJECT_ROOT: Path = Path(__file__).resolve().parents[2]
DEFAULT_RULES_PATH: Path = PROJECT_ROOT / "data" / "processed" / "rules.json"

SUPPORTED_OPERATORS: frozenset[str] = frozenset(
    {">=", "<=", ">", "<", "==", "in", "contains"}
)


class RuleLoadError(Exception):
    """Raised when rules JSON cannot be read, parsed, or validated."""


class InferenceError(Exception):
    """Raised when an error occurs while evaluating conditions or inference."""


def _is_number(value: Any) -> bool:
    """Return True for int/float, excluding bool."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _validate_rule(rule: Any, index: int, seen_ids: set[str]) -> dict[str, Any]:
    """Validate one rule loaded from JSON."""
    if not isinstance(rule, dict):
        raise RuleLoadError(f"Rule at index {index} must be a JSON object.")

    required_keys = {
        "id", "name", "conditions", "conclusion",
        "priority", "confidence", "description",
    }
    missing = required_keys - set(rule)
    if missing:
        raise RuleLoadError(
            f"Rule at index {index} is missing keys: {sorted(missing)}."
        )

    rule_id = rule["id"]
    if not isinstance(rule_id, str) or not rule_id.strip():
        raise RuleLoadError(f"Rule at index {index} has an invalid id.")

    if rule_id in seen_ids:
        raise RuleLoadError(f"Duplicate rule id: {rule_id}.")
    seen_ids.add(rule_id)

    if not isinstance(rule["name"], str):
        raise RuleLoadError(f"Rule '{rule_id}' has an invalid name.")

    if not isinstance(rule["description"], str):
        raise RuleLoadError(f"Rule '{rule_id}' has an invalid description.")

    if not isinstance(rule["conditions"], list):
        raise RuleLoadError(f"Rule '{rule_id}' conditions must be a list.")

    if not isinstance(rule["priority"], int) or isinstance(rule["priority"], bool):
        raise RuleLoadError(f"Rule '{rule_id}' priority must be an integer.")

    confidence = rule["confidence"]
    if not _is_number(confidence) or not 0 <= confidence <= 1:
        raise RuleLoadError(
            f"Rule '{rule_id}' confidence must be a number from 0 to 1."
        )

    for cond_idx, cond in enumerate(rule["conditions"]):
        if not isinstance(cond, dict):
            raise RuleLoadError(
                f"Condition #{cond_idx} of rule '{rule_id}' must be an object."
            )

        for key in ("fact", "op", "value"):
            if key not in cond:
                raise RuleLoadError(
                    f"Condition #{cond_idx} of rule '{rule_id}' is missing '{key}'."
                )

        if not isinstance(cond["fact"], str) or not cond["fact"].strip():
            raise RuleLoadError(
                f"Condition #{cond_idx} of rule '{rule_id}' has an invalid fact."
            )

        if cond["op"] not in SUPPORTED_OPERATORS:
            raise RuleLoadError(
                f"Điều kiện #{cond_idx} của luật '{rule_id}' dùng toán tử không hỗ trợ: "
                f"'{cond['op']}'. Hỗ trợ: {sorted(SUPPORTED_OPERATORS)}."
            )

    conclusion = rule["conclusion"]
    if (
        not isinstance(conclusion, dict)
        or "fact" not in conclusion
        or "value" not in conclusion
    ):
        raise RuleLoadError(
            f"Rule '{rule_id}' conclusion must contain 'fact' and 'value'."
        )

    if not isinstance(conclusion["fact"], str) or not conclusion["fact"].strip():
        raise RuleLoadError(
            f"Rule '{rule_id}' has an invalid conclusion.fact."
        )

    return dict(rule)


def load_rules(rules_path: Path | str | None = None) -> list[dict[str, Any]]:
    """Load and validate IF-THEN rules from JSON."""
    path = Path(rules_path) if rules_path is not None else DEFAULT_RULES_PATH

    if not path.is_file():
        raise RuleLoadError(f"Không tìm thấy tệp luật tại: {path}")

    try:
        raw_text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise RuleLoadError(f"Cannot read rules file '{path}': {exc}") from exc

    try:
        raw_data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise RuleLoadError(
        f"Tệp luật '{path}' không phải JSON hợp lệ: {exc}"
    ) from exc

    if not isinstance(raw_data, list):
        raise RuleLoadError("Rules file must contain a JSON array.")

    seen_ids: set[str] = set()
    return [
        _validate_rule(item, idx, seen_ids)
        for idx, item in enumerate(raw_data)
    ]



def evaluate_condition(
    condition: Mapping[str, Any],
    facts: Mapping[str, Any],
) -> bool:
    """Evaluate one condition against working memory."""
    fact_name = condition["fact"]

    if fact_name not in facts:
        return False

    actual = facts[fact_name]
    expected = condition["value"]
    op = condition["op"]

    if op in {">=", "<=", ">", "<"}:
        if not (_is_number(actual) and _is_number(expected)):
            raise InferenceError(
                f"Toán tử '{op}' yêu cầu giá trị số cho '{fact_name}', "
                f"nhận được actual={actual!r}, expected={expected!r}."
            )

        if op == ">=":
            return actual >= expected
        if op == "<=":
            return actual <= expected
        if op == ">":
            return actual > expected
        return actual < expected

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
            f"Toán tử 'in' yêu cầu một tập hợp trong điều kiện "
            f"hoặc dữ kiện đầu vào '{fact_name}'."
        )

    if op == "contains":
        if isinstance(actual, str) and isinstance(expected, str):
            return expected in actual

        if isinstance(actual, (list, tuple, set)):
            return expected in actual

        if isinstance(actual, dict):
            return expected in actual

        raise InferenceError(
            f"Toán tử 'contains' yêu cầu chuỗi, list, tuple, set "
            f"hoặc dictionary cho '{fact_name}'."
        )

    raise InferenceError(
        f"Toán tử không được hỗ trợ trong suy diễn: {op!r}."
    )



def combine_cf(cf1: float, cf2: float) -> float:
    """Combine two positive CF values using the project formula."""
    return cf1 + cf2 * (1 - cf1)


class ForwardChainingEngine:
    """Data-driven Forward Chaining engine with CF propagation."""

    def __init__(
        self,
        rules_path: Path | str | None = None,
        rules: Sequence[dict[str, Any]] | None = None,
    ) -> None:
        self.rules_path = (
            Path(rules_path) if rules_path is not None else DEFAULT_RULES_PATH
        )
        self.rules = (
            list(rules) if rules is not None else load_rules(self.rules_path)
        )

    def infer(self, initial_facts: Mapping[str, Any]) -> dict[str, Any]:
        """Run Forward Chaining and propagate certainty factors."""
        if not isinstance(initial_facts, Mapping):
            raise InferenceError("Initial facts must be a key-value mapping.")

        working_memory: dict[str, Any] = dict(initial_facts)
        derived_facts: dict[str, Any] = {}

        # Directly supplied facts have CF = 1.0.
        fact_cf: dict[str, float] = {
            fact: 1.0 for fact in initial_facts
        }

        # Store CF separately for each conclusion value.
        conclusion_cf: dict[tuple[str, Any], float] = {}

        fired_rule_ids: set[str] = set()
        recommendations: list[dict[str, Any]] = []
        recommendation_indexes: dict[str, int] = {}
        explanation_trace: list[dict[str, Any]] = []

        # Each rule can fire at most once, so inference is bounded.
        max_cycles = len(self.rules)

        for _ in range(max_cycles):
            conflict_set = []

            for rule in self.rules:
                if str(rule["id"]) in fired_rule_ids:
                    continue

                if all(
                    evaluate_condition(cond, working_memory)
                    for cond in rule["conditions"]
                ):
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
                    "cf": fact_cf.get(cond["fact"], 1.0),
                }
                for cond in winning_rule["conditions"]
            ]

            premise_cf = min(
                (item["cf"] for item in matched_conditions),
                default=1.0,
            )

            rule_cf = float(winning_rule["confidence"])
            current_cf = rule_cf * premise_cf

            conclusion_fact = str(winning_rule["conclusion"]["fact"])
            conclusion_value = winning_rule["conclusion"]["value"]
            rule_id = str(winning_rule["id"])

            # Use a stable key for the conclusion fact and value.
            cf_key = (conclusion_fact, conclusion_value)

            if cf_key in conclusion_cf:
                conclusion_cf[cf_key] = combine_cf(
                    conclusion_cf[cf_key],
                    current_cf,
                )
            else:
                conclusion_cf[cf_key] = current_cf

            combined_cf = conclusion_cf[cf_key]

            if conclusion_fact == "career_group":
                career_label = str(conclusion_value)

                # Keep the first selected career group in working memory,
                # while retaining all distinct recommendations.
                working_memory.setdefault(conclusion_fact, conclusion_value)
                derived_facts.setdefault(conclusion_fact, conclusion_value)

                if career_label not in recommendation_indexes:
                    recommendation_indexes[career_label] = len(recommendations)
                    recommendations.append(
                        {
                            "career_group": career_label,
                            "rule_id": rule_id,
                            "rule_name": str(winning_rule["name"]),
                            "priority": int(winning_rule["priority"]),
                            "confidence": rule_cf,
                            "cf": combined_cf,
                            "description": str(winning_rule["description"]),
                        }
                    )
                else:
                    index = recommendation_indexes[career_label]
                    recommendations[index]["cf"] = combined_cf

            else:
                # Only combine evidence for the same fact and same value.
                # Do not combine CF for conflicting conclusion values.
                if conclusion_fact not in working_memory:
                    working_memory[conclusion_fact] = conclusion_value
                    derived_facts[conclusion_fact] = conclusion_value
                    fact_cf[conclusion_fact] = combined_cf

                elif working_memory[conclusion_fact] == conclusion_value:
                    derived_facts[conclusion_fact] = conclusion_value
                    fact_cf[conclusion_fact] = combined_cf

            step = build_explanation_step(
            step=len(explanation_trace) + 1,
            rule=winning_rule,
            matched_conditions=matched_conditions,
            cf_premise=premise_cf,
            cf_conclusion=current_cf,
            cf_combined=combined_cf,
)
            step["cf_rule"] = rule_cf
            explanation_trace.append(step)

            fired_rule_ids.add(rule_id)

        derived_fact_confidences = {
            fact: fact_cf[fact]
            for fact in derived_facts
            if fact in fact_cf
        }

        return {
            "input_facts": dict(initial_facts),
            "derived_facts": derived_facts,
            "derived_fact_confidences": derived_fact_confidences,
            "recommendations": recommendations,
            "explanation_trace": explanation_trace,
        }


def run_forward_chaining(
    facts: Mapping[str, Any],
    rules_path: Path | str | None = None,
) -> dict[str, Any]:
    """Load rules and execute Forward Chaining."""
    engine = ForwardChainingEngine(rules_path=rules_path)
    return engine.infer(facts)
