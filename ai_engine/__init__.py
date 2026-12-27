"""AI Engine package for the High School Career Guidance Expert System."""

from ai_engine.engine.conflict_resolution import rank_rules, select_rule
from ai_engine.engine.explanation import build_explanation_step, format_explanation_trace
from ai_engine.engine.forward_chaining import (
    DEFAULT_RULES_PATH,
    ForwardChainingEngine,
    InferenceError,
    RuleLoadError,
    load_rules,
    run_forward_chaining,
)

__all__ = [
    "DEFAULT_RULES_PATH",
    "ForwardChainingEngine",
    "InferenceError",
    "RuleLoadError",
    "build_explanation_step",
    "format_explanation_trace",
    "load_rules",
    "rank_rules",
    "run_forward_chaining",
    "select_rule",
]
