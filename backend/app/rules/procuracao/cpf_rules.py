from __future__ import annotations

import re
from typing import Any

from app.rules.base_rule import BaseRule, RuleViolation

_CPF_DIGITS_RE = re.compile(r"\D")


def _clean_cpf(value: str) -> str:
    return _CPF_DIGITS_RE.sub("", value)


def _is_valid_cpf_format(value: str) -> bool:
    """Check that a CPF string has exactly 11 digits and is not all-same digit."""
    digits = _clean_cpf(value)
    if len(digits) != 11:
        return False
    if len(set(digits)) == 1:
        return False
    return True


class CpfPresenteRule(BaseRule):
    """At least one CPF field must have been extracted."""

    @property
    def name(self) -> str:
        return "CpfPresenteRule"

    def evaluate(self, context: dict[str, Any]) -> list[RuleViolation]:
        fields = context.get("extracted_fields", [])
        cpf_fields = [f for f in fields if f.field_name == "cpf"]
        if not cpf_fields:
            return [
                RuleViolation(
                    rule_name=self.name,
                    severity="critico",
                    category="cpf",
                    message=(
                        "Nenhum número de CPF foi identificado nos documentos "
                        "do processo. O CPF é obrigatório para lavratura de "
                        "procuração."
                    ),
                )
            ]
        return []


class CpfFormatoRule(BaseRule):
    """Validate that every extracted CPF has a proper format."""

    @property
    def name(self) -> str:
        return "CpfFormatoRule"

    def evaluate(self, context: dict[str, Any]) -> list[RuleViolation]:
        fields = context.get("extracted_fields", [])
        violations: list[RuleViolation] = []
        for field in fields:
            if field.field_name != "cpf":
                continue
            if not _is_valid_cpf_format(field.field_value):
                violations.append(
                    RuleViolation(
                        rule_name=self.name,
                        severity="alerta",
                        category="cpf",
                        message=(
                            f"CPF com formato inválido encontrado: "
                            f"'{field.field_value}'. Verifique se os dígitos "
                            "estão corretos."
                        ),
                    )
                )
        return violations


class CpfDivergenciaRule(BaseRule):
    """Alert when multiple different CPF values are found across documents."""

    @property
    def name(self) -> str:
        return "CpfDivergenciaRule"

    def evaluate(self, context: dict[str, Any]) -> list[RuleViolation]:
        fields = context.get("extracted_fields", [])
        cpf_values = {
            _clean_cpf(f.field_value)
            for f in fields
            if f.field_name == "cpf" and _clean_cpf(f.field_value)
        }
        if len(cpf_values) > 1:
            return [
                RuleViolation(
                    rule_name=self.name,
                    severity="critico",
                    category="cpf",
                    message=(
                        "Foram encontrados múltiplos CPFs divergentes nos "
                        f"documentos: {', '.join(sorted(cpf_values))}. "
                        "É necessário verificar qual CPF pertence ao outorgante."
                    ),
                )
            ]
        return []
