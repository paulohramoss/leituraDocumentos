from app.rules.procuracao.identification_rules import (
    DocumentoIdentificacaoRule,
    BaixaLegibilidadeRule,
)
from app.rules.procuracao.cpf_rules import (
    CpfPresenteRule,
    CpfFormatoRule,
    CpfDivergenciaRule,
)
from app.rules.procuracao.consistency_rules import (
    NomePresenteRule,
    NomeDivergenciaRule,
)
from app.rules.procuracao.completeness_rules import (
    ComprovanteEnderecoRule,
    DocumentoSemTextoRule,
)

__all__ = [
    "DocumentoIdentificacaoRule",
    "BaixaLegibilidadeRule",
    "CpfPresenteRule",
    "CpfFormatoRule",
    "CpfDivergenciaRule",
    "NomePresenteRule",
    "NomeDivergenciaRule",
    "ComprovanteEnderecoRule",
    "DocumentoSemTextoRule",
]
