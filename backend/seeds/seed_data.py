#!/usr/bin/env python3
"""Seed script for the Notary Document Triage System.

Creates sample processes, documents, extracted fields, rule results and
audit logs so the application can be explored immediately after startup.

Usage:
    python seeds/seed_data.py
"""
from __future__ import annotations

import sys
import os
import uuid
from datetime import datetime, timedelta

# Ensure the project root (backend/) is on sys.path when run directly.
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_BACKEND_DIR = os.path.dirname(_SCRIPT_DIR)
if _BACKEND_DIR not in sys.path:
    sys.path.insert(0, _BACKEND_DIR)

from app.database import SessionLocal, create_all
from app.models.audit_log import AuditLog
from app.models.document import Document
from app.models.extracted_field import ExtractedField
from app.models.manual_review import ManualReview
from app.models.process import Process
from app.models.rule_result import RuleResult


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _now(offset_days: int = 0) -> datetime:
    return datetime.utcnow() + timedelta(days=offset_days)


# ---------------------------------------------------------------------------
# Seed data definitions
# ---------------------------------------------------------------------------

PROCESSES = [
    {
        "id": uuid.UUID("11111111-0000-0000-0000-000000000001"),
        "protocol_number": "TAB-20260301-10001",
        "applicant_name": "Maria Aparecida Souza",
        "act_type": "Procuração",
        "status": "pronto_conferencia",
        "notes": "Documentação completa. Aguardando conferência final.",
        "created_at": _now(-5),
        "updated_at": _now(-1),
    },
    {
        "id": uuid.UUID("22222222-0000-0000-0000-000000000002"),
        "protocol_number": "TAB-20260310-20002",
        "applicant_name": "João Carlos Ferreira",
        "act_type": "Procuração",
        "status": "revisao_necessaria",
        "notes": "CPF divergente entre documentos. Requerente deve trazer documentação corrigida.",
        "created_at": _now(-3),
        "updated_at": _now(-1),
    },
    {
        "id": uuid.UUID("33333333-0000-0000-0000-000000000003"),
        "protocol_number": "TAB-20260320-30003",
        "applicant_name": "Ana Paula Lima",
        "act_type": "Procuração",
        "status": "rascunho",
        "notes": None,
        "created_at": _now(-1),
        "updated_at": _now(-1),
    },
]

DOCUMENTS = [
    # Process 1 – complete package
    {
        "id": uuid.UUID("aaaa0001-0000-0000-0000-000000000001"),
        "process_id": uuid.UUID("11111111-0000-0000-0000-000000000001"),
        "file_name": "rg_maria.pdf",
        "file_path": "uploads/11111111-0000-0000-0000-000000000001/rg_maria.pdf",
        "mime_type": "application/pdf",
        "detected_type": "rg",
        "legibility_status": "legivel",
        "text_content": (
            "ESTADO DE SÃO PAULO\n"
            "SECRETARIA DA SEGURANÇA PÚBLICA\n"
            "REGISTRO GERAL\n"
            "Nome: Maria Aparecida Souza\n"
            "RG: 12.345.678-9\n"
            "CPF: 123.456.789-00\n"
            "Data de Nascimento: 15/03/1980\n"
            "Estado Civil: Casada\n"
            "Órgão Emissor: SSP/SP\n"
            "Data de Emissão: 10/01/2015\n"
        ),
        "uploaded_at": _now(-5),
    },
    {
        "id": uuid.UUID("aaaa0002-0000-0000-0000-000000000001"),
        "process_id": uuid.UUID("11111111-0000-0000-0000-000000000001"),
        "file_name": "comprovante_endereco_maria.pdf",
        "file_path": "uploads/11111111-0000-0000-0000-000000000001/comprovante_endereco_maria.pdf",
        "mime_type": "application/pdf",
        "detected_type": "comprovante_endereco",
        "legibility_status": "legivel",
        "text_content": (
            "ENEL DISTRIBUIÇÃO SÃO PAULO\n"
            "Fatura de Energia Elétrica\n"
            "Cliente: Maria Aparecida Souza\n"
            "CPF: 123.456.789-00\n"
            "Endereço: Rua das Flores, 123 – São Paulo/SP\n"
            "Mês de referência: Fevereiro/2026\n"
        ),
        "uploaded_at": _now(-5),
    },
    {
        "id": uuid.UUID("aaaa0003-0000-0000-0000-000000000001"),
        "process_id": uuid.UUID("11111111-0000-0000-0000-000000000001"),
        "file_name": "cpf_maria.jpg",
        "file_path": "uploads/11111111-0000-0000-0000-000000000001/cpf_maria.jpg",
        "mime_type": "image/jpeg",
        "detected_type": "cpf",
        "legibility_status": "legivel",
        "text_content": (
            "MINISTÉRIO DA FAZENDA\n"
            "CADASTRO DE PESSOA FÍSICA\n"
            "Nome: Maria Aparecida Souza\n"
            "CPF: 123.456.789-00\n"
            "Data de Nascimento: 15/03/1980\n"
        ),
        "uploaded_at": _now(-4),
    },
    # Process 2 – CPF divergence
    {
        "id": uuid.UUID("bbbb0001-0000-0000-0000-000000000002"),
        "process_id": uuid.UUID("22222222-0000-0000-0000-000000000002"),
        "file_name": "rg_joao.pdf",
        "file_path": "uploads/22222222-0000-0000-0000-000000000002/rg_joao.pdf",
        "mime_type": "application/pdf",
        "detected_type": "rg",
        "legibility_status": "legivel",
        "text_content": (
            "REGISTRO GERAL\n"
            "Nome: João Carlos Ferreira\n"
            "RG: 98.765.432-1\n"
            "CPF: 987.654.321-00\n"
            "Data de Nascimento: 20/07/1975\n"
            "Órgão Emissor: SSP/RJ\n"
            "Data de Emissão: 05/06/2010\n"
        ),
        "uploaded_at": _now(-3),
    },
    {
        "id": uuid.UUID("bbbb0002-0000-0000-0000-000000000002"),
        "process_id": uuid.UUID("22222222-0000-0000-0000-000000000002"),
        "file_name": "cpf_joao_errado.pdf",
        "file_path": "uploads/22222222-0000-0000-0000-000000000002/cpf_joao_errado.pdf",
        "mime_type": "application/pdf",
        "detected_type": "cpf",
        "legibility_status": "baixa_legibilidade",
        "text_content": (
            "CADASTRO DE PESSOA FÍSICA\n"
            "Nome: João Carlos Ferreira\n"
            "CPF: 111.222.333-44\n"  # Different CPF – triggers divergence rule
        ),
        "uploaded_at": _now(-3),
    },
    # Process 3 – draft, no documents
]

EXTRACTED_FIELDS = [
    # Process 1 – doc 1 (RG)
    {
        "id": uuid.uuid4(),
        "document_id": uuid.UUID("aaaa0001-0000-0000-0000-000000000001"),
        "field_name": "nome_completo",
        "field_value": "Maria Aparecida Souza",
        "confidence": 0.95,
        "source_fragment": "Nome: Maria Aparecida Souza",
    },
    {
        "id": uuid.uuid4(),
        "document_id": uuid.UUID("aaaa0001-0000-0000-0000-000000000001"),
        "field_name": "cpf",
        "field_value": "123.456.789-00",
        "confidence": 0.98,
        "source_fragment": "CPF: 123.456.789-00",
    },
    {
        "id": uuid.uuid4(),
        "document_id": uuid.UUID("aaaa0001-0000-0000-0000-000000000001"),
        "field_name": "rg",
        "field_value": "12.345.678-9",
        "confidence": 0.9,
        "source_fragment": "RG: 12.345.678-9",
    },
    {
        "id": uuid.uuid4(),
        "document_id": uuid.UUID("aaaa0001-0000-0000-0000-000000000001"),
        "field_name": "data_nascimento",
        "field_value": "15/03/1980",
        "confidence": 0.92,
        "source_fragment": "Data de Nascimento: 15/03/1980",
    },
    {
        "id": uuid.uuid4(),
        "document_id": uuid.UUID("aaaa0001-0000-0000-0000-000000000001"),
        "field_name": "estado_civil",
        "field_value": "casada",
        "confidence": 0.88,
        "source_fragment": "Estado Civil: Casada",
    },
    {
        "id": uuid.uuid4(),
        "document_id": uuid.UUID("aaaa0001-0000-0000-0000-000000000001"),
        "field_name": "orgao_emissor",
        "field_value": "SSP/SP",
        "confidence": 0.95,
        "source_fragment": "Órgão Emissor: SSP/SP",
    },
    # Process 1 – doc 2 (comprovante)
    {
        "id": uuid.uuid4(),
        "document_id": uuid.UUID("aaaa0002-0000-0000-0000-000000000001"),
        "field_name": "cpf",
        "field_value": "123.456.789-00",
        "confidence": 0.97,
        "source_fragment": "CPF: 123.456.789-00",
    },
    {
        "id": uuid.uuid4(),
        "document_id": uuid.UUID("aaaa0002-0000-0000-0000-000000000001"),
        "field_name": "endereco",
        "field_value": "Rua das Flores, 123 – São Paulo/SP",
        "confidence": 0.85,
        "source_fragment": "Endereço: Rua das Flores, 123",
    },
    # Process 2 – doc 1
    {
        "id": uuid.uuid4(),
        "document_id": uuid.UUID("bbbb0001-0000-0000-0000-000000000002"),
        "field_name": "cpf",
        "field_value": "987.654.321-00",
        "confidence": 0.95,
        "source_fragment": "CPF: 987.654.321-00",
    },
    {
        "id": uuid.uuid4(),
        "document_id": uuid.UUID("bbbb0001-0000-0000-0000-000000000002"),
        "field_name": "nome_completo",
        "field_value": "João Carlos Ferreira",
        "confidence": 0.93,
        "source_fragment": "Nome: João Carlos Ferreira",
    },
    # Process 2 – doc 2 (divergent CPF)
    {
        "id": uuid.uuid4(),
        "document_id": uuid.UUID("bbbb0002-0000-0000-0000-000000000002"),
        "field_name": "cpf",
        "field_value": "111.222.333-44",
        "confidence": 0.7,
        "source_fragment": "CPF: 111.222.333-44",
    },
]

RULE_RESULTS = [
    # Process 1 – all good, just an info
    {
        "id": uuid.uuid4(),
        "process_id": uuid.UUID("11111111-0000-0000-0000-000000000001"),
        "rule_name": "DocumentoIdentificacaoRule",
        "severity": "info",
        "category": "identificacao",
        "message": "Documentos de identificação presentes e legíveis.",
        "created_at": _now(-1),
    },
    # Process 2 – critical CPF divergence
    {
        "id": uuid.uuid4(),
        "process_id": uuid.UUID("22222222-0000-0000-0000-000000000002"),
        "rule_name": "CpfDivergenciaRule",
        "severity": "critico",
        "category": "cpf",
        "message": (
            "Foram encontrados múltiplos CPFs divergentes nos documentos: "
            "11122233344, 98765432100. É necessário verificar qual CPF "
            "pertence ao outorgante."
        ),
        "created_at": _now(-2),
    },
    {
        "id": uuid.uuid4(),
        "process_id": uuid.UUID("22222222-0000-0000-0000-000000000002"),
        "rule_name": "BaixaLegibilidadeRule",
        "severity": "alerta",
        "category": "legibilidade",
        "message": (
            "O documento 'cpf_joao_errado.pdf' apresenta legibilidade "
            "'baixa_legibilidade'. Recomenda-se reenvio com melhor qualidade."
        ),
        "created_at": _now(-2),
    },
    {
        "id": uuid.uuid4(),
        "process_id": uuid.UUID("22222222-0000-0000-0000-000000000002"),
        "rule_name": "ComprovanteEnderecoRule",
        "severity": "pendencia",
        "category": "completude",
        "message": (
            "Comprovante de endereço não identificado no processo. "
            "É necessário um comprovante de residência atualizado."
        ),
        "created_at": _now(-2),
    },
]

AUDIT_LOGS = [
    # Process 1
    {
        "id": uuid.uuid4(),
        "process_id": uuid.UUID("11111111-0000-0000-0000-000000000001"),
        "action": "processo_criado",
        "details": {
            "protocol_number": "TAB-20260301-10001",
            "applicant_name": "Maria Aparecida Souza",
        },
        "created_at": _now(-5),
    },
    {
        "id": uuid.uuid4(),
        "process_id": uuid.UUID("11111111-0000-0000-0000-000000000001"),
        "action": "documento_enviado",
        "details": {"file_name": "rg_maria.pdf", "detected_type": "rg"},
        "created_at": _now(-5),
    },
    {
        "id": uuid.uuid4(),
        "process_id": uuid.UUID("11111111-0000-0000-0000-000000000001"),
        "action": "documento_enviado",
        "details": {
            "file_name": "comprovante_endereco_maria.pdf",
            "detected_type": "comprovante_endereco",
        },
        "created_at": _now(-5),
    },
    {
        "id": uuid.uuid4(),
        "process_id": uuid.UUID("11111111-0000-0000-0000-000000000001"),
        "action": "documento_enviado",
        "details": {"file_name": "cpf_maria.jpg", "detected_type": "cpf"},
        "created_at": _now(-4),
    },
    {
        "id": uuid.uuid4(),
        "process_id": uuid.UUID("11111111-0000-0000-0000-000000000001"),
        "action": "regras_executadas",
        "details": {"violations_count": 0, "status_sugerido": "pronto_conferencia"},
        "created_at": _now(-1),
    },
    # Process 2
    {
        "id": uuid.uuid4(),
        "process_id": uuid.UUID("22222222-0000-0000-0000-000000000002"),
        "action": "processo_criado",
        "details": {
            "protocol_number": "TAB-20260310-20002",
            "applicant_name": "João Carlos Ferreira",
        },
        "created_at": _now(-3),
    },
    {
        "id": uuid.uuid4(),
        "process_id": uuid.UUID("22222222-0000-0000-0000-000000000002"),
        "action": "documento_enviado",
        "details": {"file_name": "rg_joao.pdf", "detected_type": "rg"},
        "created_at": _now(-3),
    },
    {
        "id": uuid.uuid4(),
        "process_id": uuid.UUID("22222222-0000-0000-0000-000000000002"),
        "action": "regras_executadas",
        "details": {
            "violations_count": 3,
            "status_sugerido": "revisao_necessaria",
        },
        "created_at": _now(-2),
    },
    # Process 3
    {
        "id": uuid.uuid4(),
        "process_id": uuid.UUID("33333333-0000-0000-0000-000000000003"),
        "action": "processo_criado",
        "details": {
            "protocol_number": "TAB-20260320-30003",
            "applicant_name": "Ana Paula Lima",
        },
        "created_at": _now(-1),
    },
]


# ---------------------------------------------------------------------------
# Seeding
# ---------------------------------------------------------------------------


def seed(db):
    print("Creating database tables if they don't exist...")
    create_all()

    print("Inserting seed processes...")
    for p_data in PROCESSES:
        existing = db.query(Process).filter(Process.id == p_data["id"]).first()
        if not existing:
            process = Process(**p_data)
            db.add(process)
    db.commit()

    print("Inserting seed documents...")
    for d_data in DOCUMENTS:
        existing = db.query(Document).filter(Document.id == d_data["id"]).first()
        if not existing:
            document = Document(**d_data)
            db.add(document)
    db.commit()

    print("Inserting seed extracted fields...")
    for f_data in EXTRACTED_FIELDS:
        ef = ExtractedField(**f_data)
        db.add(ef)
    db.commit()

    print("Inserting seed rule results...")
    for r_data in RULE_RESULTS:
        rr = RuleResult(**r_data)
        db.add(rr)
    db.commit()

    print("Inserting seed audit logs...")
    for a_data in AUDIT_LOGS:
        log = AuditLog(**a_data)
        db.add(log)
    db.commit()

    print("Seed completed successfully.")
    print(f"  - {len(PROCESSES)} processes")
    print(f"  - {len(DOCUMENTS)} documents")
    print(f"  - {len(EXTRACTED_FIELDS)} extracted fields")
    print(f"  - {len(RULE_RESULTS)} rule results")
    print(f"  - {len(AUDIT_LOGS)} audit logs")


if __name__ == "__main__":
    db = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()
