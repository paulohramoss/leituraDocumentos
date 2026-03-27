from __future__ import annotations

import re
from typing import Any

# MVP: extração simulada via regex.
# Para produção, integrar OCR (Tesseract/AWS Textract) e LLM.

# ---------------------------------------------------------------------------
# Text extraction
# ---------------------------------------------------------------------------


def extract_text_from_file(file_path: str) -> tuple[str, str]:
    """Extract raw text from a file.

    Returns:
        (text, legibility_status) where legibility_status is one of:
        legivel | baixa_legibilidade | ilegivel
    """
    lower_path = file_path.lower()

    try:
        if lower_path.endswith(".pdf"):
            return _extract_from_pdf(file_path)
        elif any(lower_path.endswith(ext) for ext in (".png", ".jpg", ".jpeg", ".tiff", ".tif", ".bmp")):
            return _extract_from_image(file_path)
        else:
            # Attempt to read as plain text
            with open(file_path, "r", encoding="utf-8", errors="ignore") as fh:
                text = fh.read()
            if len(text.strip()) < 50:
                return text, "baixa_legibilidade"
            return text, "legivel"
    except Exception:
        return "", "ilegivel"


def _extract_from_pdf(file_path: str) -> tuple[str, str]:
    try:
        import PyPDF2  # type: ignore

        text_parts: list[str] = []
        with open(file_path, "rb") as fh:
            reader = PyPDF2.PdfReader(fh)
            for page in reader.pages:
                page_text = page.extract_text() or ""
                text_parts.append(page_text)
        full_text = "\n".join(text_parts).strip()
        if len(full_text) < 50:
            return full_text, "baixa_legibilidade"
        return full_text, "legivel"
    except Exception:
        return "", "ilegivel"


def _extract_from_image(file_path: str) -> tuple[str, str]:
    try:
        import pytesseract  # type: ignore
        from PIL import Image  # type: ignore

        img = Image.open(file_path)
        text = pytesseract.image_to_string(img, lang="por") or ""
        text = text.strip()
        if len(text) < 50:
            return text, "baixa_legibilidade"
        return text, "legivel"
    except ImportError:
        # pytesseract not available – graceful degradation
        return "", "baixa_legibilidade"
    except Exception:
        return "", "ilegivel"


# ---------------------------------------------------------------------------
# Field extraction via regex
# ---------------------------------------------------------------------------

_CPF_RE = re.compile(r"\d{3}\.?\d{3}\.?\d{3}-?\d{2}")
_RG_RE = re.compile(r"\b\d{1,2}\.?\d{3}\.?\d{3}-?[\dXx]\b")
_DATE_RE = re.compile(
    r"\b(\d{2}[/\-\.]\d{2}[/\-\.]\d{4}|\d{4}[/\-\.]\d{2}[/\-\.]\d{2})\b"
)
_NOME_RE = re.compile(
    r"(?:nome completo|nome\s*:)\s*([A-ZÀ-Ú][a-zà-ú]+(?:\s+[A-ZÀ-Úa-zà-ú]+){1,6})",
    re.IGNORECASE,
)
_ESTADO_CIVIL_RE = re.compile(
    r"\b(solteiro|solteira|casado|casada|divorciado|divorciada|viúvo|viúva|viuvo|viuva|separado|separada)\b",
    re.IGNORECASE,
)
_ENDERECO_RE = re.compile(
    r"(?:endereço\s*:|rua\s+|av\s*\.\s*|avenida\s+)([^\n,]{5,80})",
    re.IGNORECASE,
)
_DATA_EMISSAO_RE = re.compile(
    r"(?:emissão\s*:|data\s+de\s+emissão\s*:|emitido\s+em\s*:?)\s*(\d{2}[/\-\.]\d{2}[/\-\.]\d{4})",
    re.IGNORECASE,
)
_ORGAO_EMISSOR_RE = re.compile(
    r"\b(SSP[/\-]?[A-Z]{2}|DETRAN[/\-]?[A-Z]{0,2}|CNH|SESP|PCDF|PCES|PCGO|PCMG|PCPA|PCRJ|PCRS|PCSP)\b",
    re.IGNORECASE,
)


def extract_fields(text: str) -> list[dict[str, Any]]:
    """Extract structured fields from raw text using regex patterns.

    Returns a list of dicts with keys:
        field_name, field_value, confidence, source_fragment
    """
    fields: list[dict[str, Any]] = []

    # CPF
    for match in _CPF_RE.finditer(text):
        fragment = _get_fragment(text, match)
        fields.append(
            {
                "field_name": "cpf",
                "field_value": match.group(0),
                "confidence": 0.9,
                "source_fragment": fragment,
            }
        )

    # RG – avoid re-matching CPF digits
    for match in _RG_RE.finditer(text):
        value = match.group(0)
        # skip if already looks like a CPF
        if _CPF_RE.fullmatch(value.replace(".", "").replace("-", "")):
            continue
        fragment = _get_fragment(text, match)
        fields.append(
            {
                "field_name": "rg",
                "field_value": value,
                "confidence": 0.75,
                "source_fragment": fragment,
            }
        )

    # Data de nascimento – first DATE_RE match not near "emissão"
    for match in _DATE_RE.finditer(text):
        surrounding = text[max(0, match.start() - 30) : match.end() + 10].lower()
        if "emiss" in surrounding or "emitido" in surrounding:
            continue
        fragment = _get_fragment(text, match)
        fields.append(
            {
                "field_name": "data_nascimento",
                "field_value": match.group(0),
                "confidence": 0.7,
                "source_fragment": fragment,
            }
        )
        break  # only the most likely first date

    # Nome completo
    nome_match = _NOME_RE.search(text)
    if nome_match:
        fragment = _get_fragment(text, nome_match)
        fields.append(
            {
                "field_name": "nome_completo",
                "field_value": nome_match.group(1).strip(),
                "confidence": 0.85,
                "source_fragment": fragment,
            }
        )

    # Estado civil
    ec_match = _ESTADO_CIVIL_RE.search(text)
    if ec_match:
        fragment = _get_fragment(text, ec_match)
        fields.append(
            {
                "field_name": "estado_civil",
                "field_value": ec_match.group(1).strip().lower(),
                "confidence": 0.9,
                "source_fragment": fragment,
            }
        )

    # Endereço
    end_match = _ENDERECO_RE.search(text)
    if end_match:
        fragment = _get_fragment(text, end_match)
        fields.append(
            {
                "field_name": "endereco",
                "field_value": end_match.group(1).strip(),
                "confidence": 0.7,
                "source_fragment": fragment,
            }
        )

    # Data de emissão
    emissao_match = _DATA_EMISSAO_RE.search(text)
    if emissao_match:
        fragment = _get_fragment(text, emissao_match)
        fields.append(
            {
                "field_name": "data_emissao",
                "field_value": emissao_match.group(1).strip(),
                "confidence": 0.85,
                "source_fragment": fragment,
            }
        )

    # Órgão emissor
    orgao_match = _ORGAO_EMISSOR_RE.search(text)
    if orgao_match:
        fragment = _get_fragment(text, orgao_match)
        fields.append(
            {
                "field_name": "orgao_emissor",
                "field_value": orgao_match.group(0).upper(),
                "confidence": 0.8,
                "source_fragment": fragment,
            }
        )

    return fields


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _get_fragment(text: str, match: re.Match, context: int = 60) -> str:
    """Return a short text fragment surrounding a regex match."""
    start = max(0, match.start() - context)
    end = min(len(text), match.end() + context)
    return text[start:end].strip()
