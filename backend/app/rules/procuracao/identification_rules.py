from __future__ import annotations

from typing import Any

from app.rules.base_rule import BaseRule, RuleViolation

_VALID_ID_TYPES = {"rg", "cpf", "cnh"}
_POOR_LEGIBILITY = {"baixa_legibilidade", "ilegivel"}


class DocumentoIdentificacaoRule(BaseRule):
    """At least one identification document (RG, CPF or CNH) must be present."""

    @property
    def name(self) -> str:
        return "DocumentoIdentificacaoRule"

    def evaluate(self, context: dict[str, Any]) -> list[RuleViolation]:
        documents = context.get("documents", [])
        doc_types = {
            doc.detected_type for doc in documents if doc.detected_type
        }
        if not doc_types.intersection(_VALID_ID_TYPES):
            return [
                RuleViolation(
                    rule_name=self.name,
                    severity="critico",
                    category="identificacao",
                    message=(
                        "Nenhum documento de identificação (RG, CPF ou CNH) foi "
                        "identificado no processo. É obrigatório pelo menos um "
                        "documento de identificação válido."
                    ),
                )
            ]
        return []


class BaixaLegibilidadeRule(BaseRule):
    """Alert when any document has poor or unreadable legibility."""

    @property
    def name(self) -> str:
        return "BaixaLegibilidadeRule"

    def evaluate(self, context: dict[str, Any]) -> list[RuleViolation]:
        documents = context.get("documents", [])
        violations: list[RuleViolation] = []
        for doc in documents:
            if doc.legibility_status in _POOR_LEGIBILITY:
                violations.append(
                    RuleViolation(
                        rule_name=self.name,
                        severity="alerta",
                        category="legibilidade",
                        message=(
                            f"O documento '{doc.file_name}' apresenta "
                            f"legibilidade '{doc.legibility_status}'. "
                            "Recomenda-se reenvio com melhor qualidade de imagem."
                        ),
                    )
                )
        return violations
