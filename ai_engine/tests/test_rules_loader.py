"""Tests for loading and validating data/processed/rules.json."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from ai_engine.engine.forward_chaining import DEFAULT_RULES_PATH, RuleLoadError, load_rules


def test_load_default_rules_json() -> None:
    """Default rules.json exists and contains the 3 valid 2-tier sample rules."""
    assert DEFAULT_RULES_PATH.is_file()
    rules = load_rules()

    assert len(rules) == 3
    rule_ids = [rule["id"] for rule in rules]
    assert rule_ids == ["R001", "R002", "R003"]

    required_fields = {
        "id",
        "name",
        "conditions",
        "conclusion",
        "priority",
        "confidence",
        "description",
    }
    for rule in rules:
        assert required_fields.issubset(rule.keys())
        assert isinstance(rule["priority"], int)
        assert 0.0 <= rule["confidence"] <= 1.0


def test_load_rules_missing_file_raises(tmp_path: Path) -> None:
    """Loading a non-existent rules path raises RuleLoadError."""
    missing_path = tmp_path / "does_not_exist.json"
    with pytest.raises(RuleLoadError, match="Không tìm thấy tệp luật"):
        load_rules(missing_path)


def test_load_rules_invalid_json_raises(tmp_path: Path) -> None:
    """Malformed JSON raises RuleLoadError."""
    bad_file = tmp_path / "broken.json"
    bad_file.write_text("{not valid json", encoding="utf-8")

    with pytest.raises(RuleLoadError, match="không phải JSON hợp lệ"):
        load_rules(bad_file)


def test_load_rules_invalid_operator_raises(tmp_path: Path) -> None:
    """Unsupported condition operator raises RuleLoadError."""
    bad_rules = [
        {
            "id": "R999",
            "name": "Invalid Operator Rule",
            "conditions": [{"fact": "math", "op": "!=", "value": 5}],
            "conclusion": {"fact": "logical_thinking", "value": "low"},
            "priority": 1,
            "confidence": 0.5,
            "description": "Invalid operator test",
        }
    ]
    bad_file = tmp_path / "bad_op.json"
    bad_file.write_text(json.dumps(bad_rules), encoding="utf-8")

    with pytest.raises(RuleLoadError, match="toán tử không hỗ trợ"):
        load_rules(bad_file)
