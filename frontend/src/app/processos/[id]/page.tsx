'use client'

import { useEffect, useState, useCallback } from 'react'
import { useParams, useRouter } from 'next/navigation'
import Link from 'next/link'
import { format, parseISO } from 'date-fns'
import { ptBR } from 'date-fns/locale'
import {
  getProcess,
  runAnalysis,
  getAnalysisResult,
  getAuditLogs,
  submitManualReview,
} from '@/lib/api'
import type { Process, AnalysisResult, AuditLog, ManualReviewCreate } from '@/types'
import StatusBadge from '@/components/ui/StatusBadge'
import Button from '@/components/ui/Button'
import DocumentUploader from '@/components/DocumentUploader'
import DocumentCard from '@/components/DocumentCard'
import ExtractedDataPanel from '@/components/ExtractedDataPanel'
import AnalysisResultComponent from '@/components/AnalysisResult'
import AuditTimeline from '@/components/AuditTimeline'
import {
  ArrowLeftIcon,
  SparklesIcon,
  UserCircleIcon,
  DocumentTextIcon,
  TableCellsIcon,
  ShieldCheckIcon,
  ClockIcon,
  XMarkIcon,
} from '@heroicons/react/24/outline'
import clsx from 'clsx'

type TabId = 'documentos' | 'dados' | 'analise' | 'auditoria'

const TABS: { id: TabId; label: string; icon: React.ElementType }[] = [
  { id: 'documentos', label: 'Documentos', icon: DocumentTextIcon },
  { id: 'dados', label: 'Dados Extraídos', icon: TableCellsIcon },
  { id: 'analise', label: 'Análise & Alertas', icon: ShieldCheckIcon },
  { id: 'auditoria', label: 'Auditoria', icon: ClockIcon },
]

// ─── Manual Review Modal ───────────────────────────────────────────────────

interface ManualReviewModalProps {
  processId: string
  onClose: () => void
  onSuccess: () => void
}

const FINAL_STATUS_OPTIONS = [
  { value: 'concluido', label: 'Concluído' },
  { value: 'pronto_conferencia', label: 'Pronto p/ Conferência' },
  { value: 'revisao_necessaria', label: 'Revisão Necessária' },
  { value: 'em_analise', label: 'Devolver para Análise' },
  { value: 'rascunho', label: 'Arquivar como Rascunho' },
]

function ManualReviewModal({ processId, onClose, onSuccess }: ManualReviewModalProps) {
  const [form, setForm] = useState<ManualReviewCreate>({
    reviewer_name: '',
    notes: '',
    final_status: 'pronto_conferencia',
  })
  const [errors, setErrors] = useState<Partial<Record<keyof ManualReviewCreate, string>>>({})
  const [loading, setLoading] = useState(false)
  const [apiError, setApiError] = useState<string | null>(null)

  const validate = () => {
    const errs: Partial<Record<keyof ManualReviewCreate, string>> = {}
    if (!form.reviewer_name.trim()) errs.reviewer_name = 'Nome do revisor é obrigatório.'
    setErrors(errs)
    return Object.keys(errs).length === 0
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!validate()) return
    try {
      setLoading(true)
      setApiError(null)
      await submitManualReview(processId, {
        reviewer_name: form.reviewer_name.trim(),
        notes: form.notes?.trim() || undefined,
        final_status: form.final_status,
      })
      onSuccess()
      onClose()
    } catch {
      setApiError('Não foi possível registrar a revisão. Tente novamente.')
      setLoading(false)
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-50 p-4">
      <div className="bg-white rounded-2xl shadow-2xl w-full max-w-md">
        <div className="flex items-center justify-between px-6 py-4 border-b border-gray-100">
          <h2 className="text-base font-semibold text-gray-900">Revisão Manual</h2>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600 transition-colors"
          >
            <XMarkIcon className="h-5 w-5" />
          </button>
        </div>
        <form onSubmit={handleSubmit} className="p-6 space-y-5">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1.5">
              Nome do Revisor <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              value={form.reviewer_name}
              onChange={(e) => {
                setForm((p) => ({ ...p, reviewer_name: e.target.value }))
                setErrors((p) => ({ ...p, reviewer_name: undefined }))
              }}
              placeholder="Ex: Dr. Carlos Souza"
              className={clsx(
                'w-full rounded-lg border px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 transition-colors',
                errors.reviewer_name ? 'border-red-400 bg-red-50' : 'border-gray-300',
              )}
            />
            {errors.reviewer_name && (
              <p className="mt-1 text-xs text-red-600">{errors.reviewer_name}</p>
            )}
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1.5">
              Status Final
            </label>
            <select
              value={form.final_status}
              onChange={(e) => setForm((p) => ({ ...p, final_status: e.target.value }))}
              className="w-full rounded-lg border border-gray-300 px-3 py-2.5 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-blue-500 transition-colors"
            >
              {FINAL_STATUS_OPTIONS.map((opt) => (
                <option key={opt.value} value={opt.value}>
                  {opt.label}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1.5">
              Notas <span className="text-xs font-normal text-gray-400">(opcional)</span>
            </label>
            <textarea
              rows={4}
              value={form.notes}
              onChange={(e) => setForm((p) => ({ ...p, notes: e.target.value }))}
              placeholder="Observações sobre a revisão..."
              className="w-full rounded-lg border border-gray-300 px-3 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 transition-colors resize-none"
            />
          </div>

          {apiError && (
            <div className="p-3 bg-red-50 border border-red-200 rounded-lg">
              <p className="text-sm text-red-700">{apiError}</p>
            </div>
          )}

          <div className="flex justify-end gap-3 pt-2 border-t border-gray-100">
            <Button variant="secondary" onClick={onClose} type="button">
              Cancelar
            </Button>
            <Button type="submit" loading={loading}>
              Salvar Revisão
            </Button>
          </div>
        </form>
      </div>
    </div>
  )
}

// ─── Main Page ─────────────────────────────────────────────────────────────

export default function ProcessDetailPage() {
  const params = useParams()
  const router = useRouter()
  const id = params.id as string

  const [process, setProcess] = useState<Process | null>(null)
  const [analysisResult, setAnalysisResult] = useState<AnalysisResult | null>(null)
  const [auditLogs, setAuditLogs] = useState<AuditLog[]>([])
  const [loading, setLoading] = useState(true)
  const [analysisLoading, setAnalysisLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [activeTab, setActiveTab] = useState<TabId>('documentos')
  const [showReviewModal, setShowReviewModal] = useState(false)

  const loadProcess = useCallback(async () => {
    try {
      setError(null)
      const [proc, logs] = await Promise.all([
        getProcess(id),
        getAuditLogs(id).catch(() => [] as AuditLog[]),
      ])
      setProcess(proc)
      setAuditLogs(logs)

      // Try to load existing analysis
      try {
        const result = await getAnalysisResult(id)
        setAnalysisResult(result)
      } catch {
        // No analysis yet — that's fine
      }
    } catch {
      setError('Não foi possível carregar o processo. Verifique a conexão com o servidor.')
    } finally {
      setLoading(false)
    }
  }, [id])

  useEffect(() => {
    loadProcess()
  }, [loadProcess])

  const handleRunAnalysis = async () => {
    try {
      setAnalysisLoading(true)
      setActiveTab('analise')
      const result = await runAnalysis(id)
      setAnalysisResult(result)
      // Refresh process to get updated status/docs
      await loadProcess()
    } catch {
      // Keep existing result, show error
    } finally {
      setAnalysisLoading(false)
    }
  }

  const handleUploadSuccess = () => {
    loadProcess()
  }

  const handleDocumentDelete = () => {
    loadProcess()
  }

  const handleReviewSuccess = () => {
    loadProcess()
  }

  if (loading) {
    return (
      <div className="page-container flex items-center justify-center min-h-[60vh]">
        <div className="flex flex-col items-center gap-3 text-gray-500">
          <svg className="h-8 w-8 animate-spin text-blue-500" fill="none" viewBox="0 0 24 24">
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z" />
          </svg>
          <span className="text-sm">Carregando processo...</span>
        </div>
      </div>
    )
  }

  if (error || !process) {
    return (
      <div className="page-container">
        <div className="mb-6">
          <Link href="/" className="inline-flex items-center gap-1.5 text-sm text-gray-500 hover:text-gray-700">
            <ArrowLeftIcon className="h-4 w-4" />
            Voltar
          </Link>
        </div>
        <div className="p-6 bg-red-50 border border-red-200 rounded-xl">
          <p className="text-red-700 font-medium">{error || 'Processo não encontrado.'}</p>
          <button
            onClick={() => { setLoading(true); loadProcess() }}
            className="mt-2 text-sm text-red-600 underline hover:text-red-800"
          >
            Tentar novamente
          </button>
        </div>
      </div>
    )
  }

  return (
    <>
      <div className="page-container space-y-6">
        {/* Back link */}
        <div>
          <Link
            href="/"
            className="inline-flex items-center gap-1.5 text-sm text-gray-500 hover:text-gray-700 transition-colors"
          >
            <ArrowLeftIcon className="h-4 w-4" />
            Voltar ao Dashboard
          </Link>
        </div>

        {/* Header Card */}
        <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-6">
          <div className="flex flex-col md:flex-row md:items-start md:justify-between gap-4">
            {/* Info */}
            <div className="space-y-1">
              <div className="flex flex-wrap items-center gap-3">
                <span className="text-xs font-semibold text-gray-400 uppercase tracking-wider">
                  Protocolo
                </span>
                <span className="font-mono font-bold text-gray-900 text-lg">
                  {process.protocol_number}
                </span>
                <StatusBadge status={process.status} className="text-sm px-3 py-1" />
              </div>
              <h1 className="text-2xl font-bold text-gray-900">{process.applicant_name}</h1>
              <div className="flex flex-wrap gap-4 text-sm text-gray-500 mt-2">
                <span>
                  <span className="font-medium text-gray-700">Tipo de Ato:</span>{' '}
                  {process.act_type || '—'}
                </span>
                <span>
                  <span className="font-medium text-gray-700">Criado em:</span>{' '}
                  {format(parseISO(process.created_at), "dd/MM/yyyy 'às' HH:mm", { locale: ptBR })}
                </span>
                <span>
                  <span className="font-medium text-gray-700">Atualizado:</span>{' '}
                  {format(parseISO(process.updated_at), "dd/MM/yyyy 'às' HH:mm", { locale: ptBR })}
                </span>
              </div>
              {process.notes && (
                <p className="text-sm text-gray-600 mt-2 italic">
                  {process.notes}
                </p>
              )}
            </div>

            {/* Action Buttons */}
            <div className="flex flex-wrap gap-2 flex-shrink-0">
              <Button
                variant="primary"
                onClick={handleRunAnalysis}
                loading={analysisLoading}
                className="flex items-center gap-2"
              >
                <SparklesIcon className="h-4 w-4" />
                Processar Análise
              </Button>
              <Button
                variant="secondary"
                onClick={() => setShowReviewModal(true)}
                className="flex items-center gap-2"
              >
                <UserCircleIcon className="h-4 w-4" />
                Revisão Manual
              </Button>
            </div>
          </div>

          {/* Stats row */}
          <div className="flex flex-wrap gap-4 mt-4 pt-4 border-t border-gray-100">
            <div className="text-center">
              <p className="text-2xl font-bold text-gray-900">{process.documents.length}</p>
              <p className="text-xs text-gray-500">Documentos</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold text-gray-900">
                {process.documents.reduce((acc, d) => acc + d.extracted_fields.length, 0)}
              </p>
              <p className="text-xs text-gray-500">Campos Extraídos</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold text-gray-900">{process.rule_results.length}</p>
              <p className="text-xs text-gray-500">Regras Verificadas</p>
            </div>
            {process.manual_reviews.length > 0 && (
              <div className="text-center">
                <p className="text-2xl font-bold text-gray-900">{process.manual_reviews.length}</p>
                <p className="text-xs text-gray-500">Revisões Manuais</p>
              </div>
            )}
          </div>
        </div>

        {/* Tabs */}
        <div className="bg-white rounded-xl border border-gray-200 shadow-sm overflow-hidden">
          {/* Tab navigation */}
          <div className="border-b border-gray-200 overflow-x-auto">
            <nav className="flex -mb-px">
              {TABS.map(({ id: tabId, label, icon: Icon }) => (
                <button
                  key={tabId}
                  onClick={() => setActiveTab(tabId)}
                  className={clsx(
                    'flex items-center gap-2 px-5 py-4 text-sm font-medium border-b-2 whitespace-nowrap transition-colors',
                    activeTab === tabId
                      ? 'border-blue-500 text-blue-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300',
                  )}
                >
                  <Icon className="h-4 w-4" />
                  {label}
                  {tabId === 'documentos' && process.documents.length > 0 && (
                    <span className="inline-flex items-center justify-center h-5 w-5 rounded-full bg-gray-100 text-xs font-semibold text-gray-600">
                      {process.documents.length}
                    </span>
                  )}
                  {tabId === 'analise' && process.rule_results.length > 0 && (
                    <span className="inline-flex items-center justify-center h-5 w-5 rounded-full bg-red-100 text-xs font-semibold text-red-600">
                      {process.rule_results.length}
                    </span>
                  )}
                </button>
              ))}
            </nav>
          </div>

          {/* Tab content */}
          <div className="p-6">
            {/* Documentos */}
            {activeTab === 'documentos' && (
              <div className="space-y-6">
                <DocumentUploader
                  processId={process.id}
                  onUploadSuccess={handleUploadSuccess}
                />
                {process.documents.length > 0 ? (
                  <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                    {process.documents.map((doc) => (
                      <DocumentCard
                        key={doc.id}
                        document={doc}
                        onDelete={handleDocumentDelete}
                      />
                    ))}
                  </div>
                ) : (
                  <div className="flex flex-col items-center py-10 text-center">
                    <DocumentTextIcon className="h-10 w-10 text-gray-300 mb-3" />
                    <p className="text-gray-500">Nenhum documento enviado ainda.</p>
                    <p className="text-sm text-gray-400 mt-1">
                      Use a área acima para adicionar documentos ao processo.
                    </p>
                  </div>
                )}
              </div>
            )}

            {/* Dados Extraídos */}
            {activeTab === 'dados' && (
              <ExtractedDataPanel documents={process.documents} />
            )}

            {/* Análise & Alertas */}
            {activeTab === 'analise' && (
              <AnalysisResultComponent
                result={analysisResult}
                loading={analysisLoading}
              />
            )}

            {/* Auditoria */}
            {activeTab === 'auditoria' && (
              <AuditTimeline logs={auditLogs} />
            )}
          </div>
        </div>

        {/* Manual reviews history */}
        {process.manual_reviews.length > 0 && (
          <div className="bg-white rounded-xl border border-gray-200 shadow-sm p-6">
            <h2 className="text-base font-semibold text-gray-700 mb-4">
              Histórico de Revisões Manuais
            </h2>
            <div className="space-y-3">
              {process.manual_reviews.map((review) => (
                <div
                  key={review.id}
                  className="flex gap-4 p-4 bg-gray-50 rounded-lg border border-gray-100"
                >
                  <UserCircleIcon className="h-8 w-8 text-gray-400 flex-shrink-0" />
                  <div className="flex-1 min-w-0">
                    <div className="flex flex-wrap items-center gap-2 mb-1">
                      <span className="text-sm font-semibold text-gray-900">
                        {review.reviewer_name}
                      </span>
                      <span className="text-xs text-gray-400">
                        {format(parseISO(review.reviewed_at), "dd/MM/yyyy 'às' HH:mm", {
                          locale: ptBR,
                        })}
                      </span>
                      <StatusBadge status={review.final_status as import('@/types').ProcessStatus} />
                    </div>
                    {review.notes && (
                      <p className="text-sm text-gray-600">{review.notes}</p>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Manual Review Modal */}
      {showReviewModal && (
        <ManualReviewModal
          processId={id}
          onClose={() => setShowReviewModal(false)}
          onSuccess={handleReviewSuccess}
        />
      )}
    </>
  )
}
