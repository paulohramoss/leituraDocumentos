'use client'

import { useState } from 'react'
import { format, parseISO } from 'date-fns'
import { ptBR } from 'date-fns/locale'
import type { Document, DocumentType, LegibilityStatus } from '@/types'
import { deleteDocument } from '@/lib/api'
import {
  DocumentIcon,
  PhotoIcon,
  TrashIcon,
  ExclamationTriangleIcon,
} from '@heroicons/react/24/outline'
import Badge from '@/components/ui/Badge'
import clsx from 'clsx'

interface DocumentCardProps {
  document: Document
  onDelete: () => void
}

const DOCUMENT_TYPE_LABELS: Record<DocumentType, string> = {
  rg: 'RG',
  cpf: 'CPF',
  cnh: 'CNH',
  certidao_casamento: 'Certidão de Casamento',
  comprovante_endereco: 'Comprovante de Endereço',
  procuracao_anterior: 'Procuração Anterior',
  outros: 'Outros',
}

const LEGIBILITY_LABELS: Record<LegibilityStatus, string> = {
  pendente: 'Pendente',
  legivel: 'Legível',
  baixa_legibilidade: 'Baixa Legibilidade',
  ilegivel: 'Ilegível',
}

const LEGIBILITY_VARIANTS: Record<LegibilityStatus, 'default' | 'success' | 'warning' | 'error' | 'info'> = {
  pendente: 'default',
  legivel: 'success',
  baixa_legibilidade: 'warning',
  ilegivel: 'error',
}

function FileIcon({ mimeType }: { mimeType: string }) {
  if (mimeType === 'application/pdf') {
    return (
      <div className="flex items-center justify-center w-10 h-10 rounded-lg bg-red-100">
        <DocumentIcon className="h-6 w-6 text-red-600" />
      </div>
    )
  }
  return (
    <div className="flex items-center justify-center w-10 h-10 rounded-lg bg-blue-100">
      <PhotoIcon className="h-6 w-6 text-blue-600" />
    </div>
  )
}

export default function DocumentCard({ document, onDelete }: DocumentCardProps) {
  const [deleting, setDeleting] = useState(false)
  const [showConfirm, setShowConfirm] = useState(false)

  const handleDelete = async () => {
    try {
      setDeleting(true)
      await deleteDocument(document.id)
      onDelete()
    } catch {
      setDeleting(false)
      setShowConfirm(false)
    }
  }

  return (
    <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-4 flex flex-col gap-3">
      {/* Header */}
      <div className="flex items-start gap-3">
        <FileIcon mimeType={document.mime_type} />
        <div className="flex-1 min-w-0">
          <p className="text-sm font-medium text-gray-900 truncate">{document.file_name}</p>
          <p className="text-xs text-gray-400 mt-0.5">
            Enviado em {format(parseISO(document.uploaded_at), "dd/MM/yyyy 'às' HH:mm", { locale: ptBR })}
          </p>
        </div>
      </div>

      {/* Badges */}
      <div className="flex flex-wrap gap-2">
        {document.detected_type && (
          <Badge variant="info">
            {DOCUMENT_TYPE_LABELS[document.detected_type]}
          </Badge>
        )}
        <Badge variant={LEGIBILITY_VARIANTS[document.legibility_status]}>
          {LEGIBILITY_LABELS[document.legibility_status]}
        </Badge>
        <Badge variant="default">
          {document.extracted_fields.length} campo{document.extracted_fields.length !== 1 ? 's' : ''} extraído{document.extracted_fields.length !== 1 ? 's' : ''}
        </Badge>
      </div>

      {/* Delete button / confirmation */}
      {!showConfirm ? (
        <button
          onClick={() => setShowConfirm(true)}
          className="flex items-center gap-1.5 text-xs text-red-500 hover:text-red-700 transition-colors self-start"
        >
          <TrashIcon className="h-4 w-4" />
          Excluir
        </button>
      ) : (
        <div className="flex items-center gap-2 p-2 bg-red-50 rounded-lg border border-red-200">
          <ExclamationTriangleIcon className="h-4 w-4 text-red-500 flex-shrink-0" />
          <span className="text-xs text-red-700 flex-1">Confirmar exclusão?</span>
          <button
            onClick={handleDelete}
            disabled={deleting}
            className={clsx(
              'px-2 py-1 rounded text-xs font-medium text-white',
              deleting ? 'bg-red-300 cursor-not-allowed' : 'bg-red-600 hover:bg-red-700',
            )}
          >
            {deleting ? 'Excluindo...' : 'Sim'}
          </button>
          <button
            onClick={() => setShowConfirm(false)}
            className="px-2 py-1 rounded text-xs font-medium text-gray-600 bg-white border border-gray-300 hover:bg-gray-50"
          >
            Não
          </button>
        </div>
      )}
    </div>
  )
}
