import type { Document } from '@/types'
import { DocumentTextIcon } from '@heroicons/react/24/outline'
import clsx from 'clsx'

interface ExtractedDataPanelProps {
  documents: Document[]
}

const FIELD_LABELS: Record<string, string> = {
  nome_completo: 'Nome Completo',
  cpf: 'CPF',
  rg: 'RG',
  data_nascimento: 'Data de Nascimento',
  endereco: 'Endereço',
  cidade: 'Cidade',
  estado: 'Estado',
  cep: 'CEP',
  email: 'E-mail',
  telefone: 'Telefone',
  data_emissao: 'Data de Emissão',
  data_validade: 'Data de Validade',
  orgao_emissor: 'Órgão Emissor',
  naturalidade: 'Naturalidade',
  nacionalidade: 'Nacionalidade',
  estado_civil: 'Estado Civil',
  profissao: 'Profissão',
  numero_registro: 'Número de Registro',
  outorgante: 'Outorgante',
  outorgado: 'Outorgado',
  poderes: 'Poderes',
}

function fieldLabel(name: string): string {
  return FIELD_LABELS[name] ?? name.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase())
}

function ConfidenceBadge({ confidence }: { confidence: number }) {
  const pct = Math.round(confidence * 100)
  let classes = ''
  if (confidence >= 0.8) {
    classes = 'bg-green-100 text-green-700'
  } else if (confidence >= 0.5) {
    classes = 'bg-yellow-100 text-yellow-700'
  } else {
    classes = 'bg-red-100 text-red-700'
  }
  return (
    <span className={clsx('inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium', classes)}>
      {pct}%
    </span>
  )
}

export default function ExtractedDataPanel({ documents }: ExtractedDataPanelProps) {
  const docsWithFields = documents.filter((d) => d.extracted_fields.length > 0)

  if (docsWithFields.length === 0) {
    return (
      <div className="flex flex-col items-center py-16 text-center">
        <DocumentTextIcon className="h-12 w-12 text-gray-300 mb-3" />
        <p className="text-gray-500 font-medium">Nenhum campo extraído ainda</p>
        <p className="text-sm text-gray-400 mt-1">
          Execute a análise para extrair dados dos documentos enviados.
        </p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {docsWithFields.map((doc) => (
        <div key={doc.id} className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
          <div className="px-4 py-3 bg-gray-50 border-b border-gray-100 flex items-center gap-2">
            <DocumentTextIcon className="h-4 w-4 text-gray-500" />
            <span className="text-sm font-semibold text-gray-700">{doc.file_name}</span>
          </div>
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-100">
              <thead>
                <tr className="bg-gray-50">
                  <th className="px-4 py-2.5 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">
                    Campo
                  </th>
                  <th className="px-4 py-2.5 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">
                    Valor
                  </th>
                  <th className="px-4 py-2.5 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">
                    Confiança
                  </th>
                  <th className="px-4 py-2.5 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">
                    Fragmento
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {doc.extracted_fields.map((field) => (
                  <tr key={field.id} className="hover:bg-gray-50">
                    <td className="px-4 py-3 text-sm font-medium text-gray-700 whitespace-nowrap">
                      {fieldLabel(field.field_name)}
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-900 max-w-xs">
                      <span className="truncate block">{field.field_value || '—'}</span>
                    </td>
                    <td className="px-4 py-3 text-sm whitespace-nowrap">
                      <ConfidenceBadge confidence={field.confidence} />
                    </td>
                    <td className="px-4 py-3 text-xs text-gray-500 max-w-xs">
                      {field.source_fragment ? (
                        <span className="italic truncate block" title={field.source_fragment}>
                          {field.source_fragment}
                        </span>
                      ) : (
                        <span className="text-gray-300">—</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      ))}
    </div>
  )
}
