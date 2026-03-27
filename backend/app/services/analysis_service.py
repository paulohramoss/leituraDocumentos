from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy.orm import Session

from app.models.rule_result import RuleResult
from app.repositories import document_repo, process_repo, audit_repo
from app.rules.engine import RulesEngine
from app.rules.procuracao import (
    BaixaLegibilidadeRule,
    ComprovanteEnderecoRule,
    CpfDivergenciaRule,
    CpfFormatoRule,
    CpfPresenteRule,
    DocumentoIdentificacaoRule,
    DocumentoSemTextoRule,
    NomeDivergenciaRule,
    NomePresenteRule,
)
from app.services.classification_service import classify_document
from app.services.extraction_service import extract_fields, extract_text_from_file

_ALL_RULES = [
    DocumentoIdentificacaoRule(),
    BaixaLegibilidadeRule(),
    CpfPresenteRule(),
    CpfFormatoRule(),
    CpfDivergenciaRule(),
    NomePresenteRule(),
    NomeDivergenciaRule(),
    ComprovanteEnderecoRule(),
    DocumentoSemTextoRule(),
]


def run_analysis(db: Session, process_id: uuid.UUID) -> dict[str, Any]:
    """Orchestrate document analysis for a process.

    Steps:
    1. Load process + documents.
    2. For each document without text: extract text, classify, extract fields,
       persist updates.
    3. Build rules context.
    4. Run the rules engine.
    5. Persist rule results (replacing previous ones).
    6. Determine suggested status.
    7. Write audit log.
    8. Return analysis result dict.
    """
    # 1. Load process
    process = process_repo.get_by_id(db, process_id)
    if process is None:
        raise ValueError(f"Process {process_id} not found")

    documents = document_repo.get_by_process(db, process_id)

    # 2. Process each document
    all_fields: list[Any] = []
    for doc in documents:
        # Extract text if not yet done
        if not doc.text_content:
            try:
                text, legibility = extract_text_from_file(doc.file_path)
            except Exception:
                text, legibility = "", "ilegivel"

            doc.text_content = text
            doc.legibility_status = legibility

            # Classify
            doc.detected_type = classify_document(doc.file_name, text)

            db.add(doc)
            db.flush()

            # Extract fields and save
            if text:
                raw_fields = extract_fields(text)
                for raw in raw_fields:
                    from app.models.extracted_field import ExtractedField

                    ef = ExtractedField(
                        document_id=doc.id,
                        field_name=raw["field_name"],
                        field_value=raw["field_value"],
                        confidence=raw.get("confidence", 0.0),
                        source_fragment=raw.get("source_fragment"),
                    )
                    db.add(ef)
                db.flush()

                # Reload doc to get fresh extracted_fields
                db.refresh(doc)

        all_fields.extend(doc.extracted_fields)

    db.commit()

    # Reload documents with relationships after commit
    documents = document_repo.get_by_process(db, process_id)
    all_fields = []
    for doc in documents:
        all_fields.extend(doc.extracted_fields)

    # 3. Build context
    context: dict[str, Any] = {
        "process": process,
        "documents": documents,
        "extracted_fields": all_fields,
        "document_types": [d.detected_type for d in documents if d.detected_type],
    }

    # 4. Run rules engine
    engine = RulesEngine(rules=_ALL_RULES)
    violations = engine.run(context)

    # 5. Persist rule results – delete old ones first
    db.query(RuleResult).filter(RuleResult.process_id == process_id).delete()
    db.flush()

    saved_rule_results: list[RuleResult] = []
    for v in violations:
        rr = RuleResult(
            process_id=process_id,
            rule_name=v.rule_name,
            severity=v.severity,
            category=v.category,
            message=v.message,
        )
        db.add(rr)
        saved_rule_results.append(rr)
    db.commit()

    # Refresh all saved rule results
    for rr in saved_rule_results:
        db.refresh(rr)

    # 6. Determine suggested status
    severities = {v.severity for v in violations}
    if "critico" in severities:
        status_sugerido = "revisao_necessaria"
    elif "pendencia" in severities:
        status_sugerido = "revisao_necessaria"
    elif "alerta" in severities:
        status_sugerido = "pronto_conferencia"
    else:
        status_sugerido = "pronto_conferencia"

    # Update process status
    process.status = status_sugerido
    db.add(process)
    db.commit()

    # Proxima acao suggestion
    proxima_acao = _proxima_acao(status_sugerido, severities)

    # 7. Audit log
    audit_repo.create_log(
        db,
        process_id,
        "regras_executadas",
        {
            "violations_count": len(violations),
            "status_sugerido": status_sugerido,
            "severities": list(severities),
        },
    )

    # 8. Build result
    pendencias = [rr for rr in saved_rule_results if rr.severity == "pendencia"]
    alertas = [rr for rr in saved_rule_results if rr.severity == "alerta"]
    inconsistencias = [rr for rr in saved_rule_results if rr.severity == "critico"]

    return {
        "process_id": process_id,
        "status_sugerido": status_sugerido,
        "documentos_identificados": documents,
        "campos_extraidos": all_fields,
        "pendencias": pendencias,
        "alertas": alertas,
        "inconsistencias": inconsistencias,
        "proxima_acao": proxima_acao,
    }


def get_last_analysis(db: Session, process_id: uuid.UUID) -> dict[str, Any]:
    """Return the most recent analysis result for a process (from stored data)."""
    process = process_repo.get_by_id(db, process_id)
    if process is None:
        raise ValueError(f"Process {process_id} not found")

    documents = document_repo.get_by_process(db, process_id)
    all_fields: list[Any] = []
    for doc in documents:
        all_fields.extend(doc.extracted_fields)

    rule_results = process.rule_results

    pendencias = [rr for rr in rule_results if rr.severity == "pendencia"]
    alertas = [rr for rr in rule_results if rr.severity == "alerta"]
    inconsistencias = [rr for rr in rule_results if rr.severity == "critico"]

    severities = {rr.severity for rr in rule_results}
    if "critico" in severities:
        status_sugerido = "revisao_necessaria"
    elif "pendencia" in severities:
        status_sugerido = "revisao_necessaria"
    elif "alerta" in severities:
        status_sugerido = "pronto_conferencia"
    else:
        status_sugerido = process.status

    proxima_acao = _proxima_acao(status_sugerido, severities)

    return {
        "process_id": process_id,
        "status_sugerido": status_sugerido,
        "documentos_identificados": documents,
        "campos_extraidos": all_fields,
        "pendencias": pendencias,
        "alertas": alertas,
        "inconsistencias": inconsistencias,
        "proxima_acao": proxima_acao,
    }


def _proxima_acao(status: str, severities: set[str]) -> str:
    if "critico" in severities:
        return (
            "Corrija as inconsistências críticas antes de prosseguir. "
            "Verifique CPF divergente ou ausência de documentos obrigatórios."
        )
    if "pendencia" in severities:
        return (
            "Solicite ao requerente os documentos pendentes identificados "
            "(comprovante de endereço, documento de identificação, etc.)."
        )
    if "alerta" in severities:
        return (
            "Confira os alertas gerados e valide manualmente os dados extraídos "
            "antes de lavrar o ato."
        )
    return (
        "Documentação aparentemente completa. Realize a conferência final "
        "dos dados e prossiga para a lavratura do ato."
    )
