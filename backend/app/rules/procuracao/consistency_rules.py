from __future__ import annotations

import re
from typing import Any

from app.rules.base_rule import BaseRule, RuleViolation


def _normalize_name(name: str) -> str:
    """Lowercase, strip extra spaces and remove accents for comparison."""
    name = name.lower().strip()
    name = re.sub(r"\s+", " ", name)
    # Remove common stopwords that may vary
    for stop in ("de", "da", "do", "das", "dos", "e"):
        name = re.sub(rf"\b{stop}\b", "", name)
    return re.sub(r"\s+", " ", name).strip()


def _names_are_similar(a: str, b: str, threshold: float = 0.6) -> bool:
    """Simple Jaccard token similarity between two name strings."""
    tokens_a = set(_normalize_name(a).split())
    tokens_b = set(_normalize_name(b).split())
    if not tokens_a or not tokens_b:
        return True  # can't compare – don't flag
    intersection = tokens_a & tokens_b
    union = tokens_a | tokens_b
    return len(intersection) / len(union) >= threshold


class NomePresenteRule(BaseRule):
    """At least one nome_completo must be extracted."""

    @property
    def name(self) -> str:
        return "NomePresenteRule"

    def evaluate(self, context: dict[str, Any]) -> list[RuleViolation]:
        fields = context.get("extracted_fields", [])
        nome_fields = [f for f in fields if f.field_name == "nome_completo"]
        if not nome_fields:
            return [
                RuleViolation(
                    rule_name=self.name,
                    severity="pendencia",
                    category="nome",
                    message=(
                        "Nenhum nome completo foi identificado nos documentos. "
                        "O nome do outorgante é necessário para lavratura de "
                        "procuração."
                    ),
                )
            ]
        return []


class NomeDivergenciaRule(BaseRule):
    """Alert when multiple nome_completo values differ significantly."""

    @property
    def name(self) -> str:
        return "NomeDivergenciaRule"

    def evaluate(self, context: dict[str, Any]) -> list[RuleViolation]:
        fields = context.get("extracted_fields", [])
        nome_values = [
            f.field_value for f in fields if f.field_name == "nome_completo"
        ]
        if len(nome_values) < 2:
            return []

        violations: list[RuleViolation] = []
        reference = nome_values[0]
        for other in nome_values[1:]:
            if not _names_are_similar(reference, other):
                violations.append(
                    RuleViolation(
                        rule_name=self.name,
                        severity="alerta",
                        category="nome",
                        message=(
                            "Nomes divergentes encontrados nos documentos: "
                            f"'{reference}' vs '{other}'. "
                            "Verifique se todos os documentos pertencem à mesma "
                            "pessoa."
                        ),
                    )
                )
                break  # one alert is enough
        return violations
