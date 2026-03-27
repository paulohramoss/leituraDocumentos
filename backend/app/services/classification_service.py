from __future__ import annotations

# MVP: heuristic classification - prepared for future LLM/OCR integration


_CLASSIFICATION_KEYWORDS: dict[str, list[str]] = {
    "rg": [
        "registro geral",
        "carteira de identidade",
        " rg ",
        "identidade",
    ],
    "cpf": [
        "cadastro de pessoa física",
        "cadastro pessoa física",
        "cadastro de pessoas físicas",
        " cpf ",
    ],
    "cnh": [
        "carteira nacional de habilitação",
        "carteira nacional",
        "habilitação",
        "detran",
        " cnh ",
    ],
    "certidao_casamento": [
        "certidão de casamento",
        "certidao de casamento",
        "certidão",
        "certidao",
        "casamento",
        "matrimônio",
        "matrimonio",
        "nupc",
    ],
    "comprovante_endereco": [
        "comprovante de endereço",
        "comprovante de residência",
        "comprovante endereco",
        "conta de luz",
        "conta de água",
        "conta de gas",
        "conta de gás",
        "fatura",
        "comprovante",
        "residência",
        "residencia",
        "endereço",
        "endereco",
    ],
    "procuracao_anterior": [
        "procuração",
        "procuracao",
        "mandato",
        "outorgante",
        "outorgado",
        "poderes",
    ],
}


def _normalize(text: str) -> str:
    """Lowercase and normalize text for matching."""
    return text.lower().strip()


def classify_document(file_name: str, text_content: str | None) -> str:
    """Classify a document based on file name and text content heuristics.

    Returns one of: rg | cpf | cnh | certidao_casamento |
                    comprovante_endereco | procuracao_anterior | outros
    """
    normalized_name = _normalize(file_name)

    # Check file name first (fast path)
    for doc_type, keywords in _CLASSIFICATION_KEYWORDS.items():
        for kw in keywords:
            if kw.strip() in normalized_name:
                return doc_type

    # Specific short token checks for file name
    name_tokens = set(normalized_name.replace("_", " ").replace("-", " ").split())
    if "rg" in name_tokens:
        return "rg"
    if "cpf" in name_tokens:
        return "cpf"
    if "cnh" in name_tokens:
        return "cnh"

    # Then check text content
    if text_content:
        normalized_text = _normalize(text_content)

        for doc_type, keywords in _CLASSIFICATION_KEYWORDS.items():
            for kw in keywords:
                if kw.strip() in normalized_text:
                    return doc_type

    return "outros"
