from __future__ import annotations

from typing import Any

from app.rules.base_rule import BaseRule, RuleViolation


class RulesEngine:
    """Executes a collection of rules against a context and returns violations."""

    def __init__(self, rules: list[BaseRule]) -> None:
        self._rules = rules

    def run(self, context: dict[str, Any]) -> list[RuleViolation]:
        """Run all rules and collect violations.

        Args:
            context: Shared evaluation context passed to every rule.

        Returns:
            Flat list of all RuleViolation instances produced.
        """
        violations: list[RuleViolation] = []
        for rule in self._rules:
            try:
                result = rule.evaluate(context)
                violations.extend(result)
            except Exception as exc:  # noqa: BLE001
                # A failing rule should not break the entire analysis
                violations.append(
                    RuleViolation(
                        rule_name=rule.name,
                        severity="alerta",
                        category="sistema",
                        message=f"Erro ao executar regra '{rule.name}': {exc}",
                    )
                )
        return violations
