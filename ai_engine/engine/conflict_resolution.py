"""Conflict Resolution module for selecting the highest-priority satisfied rule.

Resolution policy (deterministic):
1. Higher ``priority`` (integer) wins.
2. If ``priority`` is tied, higher ``confidence`` (float in [0.0, 1.0]) wins.
3. If both ``priority`` and ``confidence`` are tied, lexicographically smaller
   rule ``id`` wins (e.g., ``"R001"`` before ``"R002"``) so selection is always
   reproducible regardless of rule order in ``rules.json``.
"""

from __future__ import annotations

from typing import Any, Mapping, Sequence


def rule_sort_key(rule: Mapping[str, Any]) -> tuple[int, float, str]:
    """Return a deterministic sort key for conflict resolution.

    Args:
        rule: Rule dictionary containing ``priority``, ``confidence``, and ``id``.

    Returns:
        Tuple ``(-priority, -confidence, id)`` suitable for ascending sort.
    """
    return (
        -int(rule["priority"]),
        -float(rule["confidence"]),
        str(rule["id"]),
    )


def rank_rules(candidate_rules: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    """Sort candidate rules from highest priority to lowest priority.

    Args:
        candidate_rules: Rules whose conditions are currently satisfied.

    Returns:
        A new list of rules ordered by ``priority`` descending,
        ``confidence`` descending, and ``id`` ascending on ties.
    """
    return sorted(candidate_rules, key=rule_sort_key)


def select_rule(candidate_rules: Sequence[dict[str, Any]]) -> dict[str, Any] | None:
    """Select the single winning rule from a conflict set.

    Args:
        candidate_rules: Rules whose conditions are currently satisfied.

    Returns:
        The highest-ranked rule, or ``None`` if ``candidate_rules`` is empty.
    """
    if not candidate_rules:
        return None
    return min(candidate_rules, key=rule_sort_key)
