"""Tests for Conflict Resolution priority, confidence, and deterministic tie-breaking."""

from __future__ import annotations

from ai_engine.engine.conflict_resolution import rank_rules, select_rule


def _make_rule(rule_id: str, priority: int, confidence: float) -> dict[str, object]:
    return {
        "id": rule_id,
        "name": f"Rule {rule_id}",
        "conditions": [{"fact": "x", "op": "==", "value": 1}],
        "conclusion": {"fact": "y", "value": rule_id},
        "priority": priority,
        "confidence": confidence,
        "description": "Test rule",
    }


def test_priority_takes_precedence_over_confidence() -> None:
    """Higher priority wins even when confidence is lower."""
    low_priority_high_conf = _make_rule("R001", priority=10, confidence=0.99)
    high_priority_low_conf = _make_rule("R002", priority=20, confidence=0.55)

    winner = select_rule([low_priority_high_conf, high_priority_low_conf])
    assert winner is not None
    assert winner["id"] == "R002"


def test_confidence_breaks_priority_tie() -> None:
    """When priority is equal, higher confidence wins."""
    lower_conf = _make_rule("R001", priority=15, confidence=0.75)
    higher_conf = _make_rule("R002", priority=15, confidence=0.90)

    winner = select_rule([lower_conf, higher_conf])
    assert winner is not None
    assert winner["id"] == "R002"


def test_equal_priority_and_confidence_breaks_tie_by_id_ascending() -> None:
    """When priority and confidence are both equal, smaller rule id wins deterministically."""
    rule_b = _make_rule("R002", priority=15, confidence=0.80)
    rule_a = _make_rule("R001", priority=15, confidence=0.80)

    ranked_order_1 = [rule["id"] for rule in rank_rules([rule_b, rule_a])]
    ranked_order_2 = [rule["id"] for rule in rank_rules([rule_a, rule_b])]

    assert ranked_order_1 == ["R001", "R002"]
    assert ranked_order_2 == ["R001", "R002"]
    winner = select_rule([rule_b, rule_a])
    assert winner is not None
    assert winner["id"] == "R001"


def test_select_rule_returns_none_for_empty_set() -> None:
    """Empty conflict set returns None cleanly."""
    assert select_rule([]) is None
    assert rank_rules([]) == []
