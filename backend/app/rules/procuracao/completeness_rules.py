from __future__ import annotations

from typing import Any

from app.rules.base_rule import BaseRule, RuleViolation


class ComprovanteEnderecoRule(BaseRule):
    """At least one comprovante_endereco must be present."""

    @property
    def name(self) -> str:
        return "ComprovanteEnderecoRule"

    def evaluate(self, context: dict[str, Any]) -> list[RuleViolation]:
        documents = context.get("documents", [])
        types = {doc.detected_type for doc in documents if doc.detected_type}
        if "comprovante_endereco" not in types:
            return [
                RuleViolation(
                    rule_name=self.name,
                    severity="pendencia",
                    category="completude",
                    message=(
                        "Comprovante de endereço não identificado no processo. "
                        "É necessário um comprovante de residência atualizado "
                        "(conta de luz, água, extrato bancário, etc.)."
                    ),
                )
            ]
        return []


class DocumentoSemTextoRule(BaseRule):
    """Alert when a document has no extracted text."""

    @property
    def name(self) -> str:
        return "DocumentoSemTextoRule"

    def evaluate(self, context: dict[str, Any]) -> list[RuleViolation]:
        documents = context.get("documents", [])
        violations: list[RuleViolation] = []
        for doc in documents:
            if not doc.text_content or not doc.text_content.strip():
                violations.append(
                    RuleViolation(
                        rule_name=self.name,
                        severity="alerta",
                        category="completude",
                        message=(
                            f"Não foi possível extrair texto do documento "
                            f"'{doc.file_name}'. O documento pode estar ilegível "
                            "ou em formato não suportado para extração automática."
                        ),
                    )
                )
        return violations
