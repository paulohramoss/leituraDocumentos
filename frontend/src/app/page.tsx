'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { getProcesses } from '@/lib/api'
import type { ProcessListItem, ProcessStatus } from '@/types'
import ProcessTable from '@/components/ProcessTable'
import { DocumentPlusIcon } from '@heroicons/react/24/outline'

const STATUS_LABELS: Record<ProcessStatus, string> = {
  rascunho: 'Rascunho',
  em_analise: 'Em Análise',
  revisao_necessaria: 'Revisão Necessária',
  pronto_conferencia: 'Pronto p/ Conferência',
  concluido: 'Concluído',
}

interface StatusCount {
  status: ProcessStatus
  count: number
  color: string
}

export default function DashboardPage() {
  const [processes, setProcesses] = useState<ProcessListItem[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  const loadProcesses = async () => {
    try {
      setLoading(true)
      setError(null)
      const data = await getProcesses()
      setProcesses(data)
    } catch {
      setError('Não foi possível carregar os processos. Verifique a conexão com o servidor.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadProcesses()
  }, [])

  const statusCounts: StatusCount[] = [
    {
      status: 'rascunho',
      count: processes.filter((p) => p.status === 'rascunho').length,
      color: 'bg-gray-100 text-gray-700 border-gray-200',
    },
    {
      status: 'em_analise',
      count: processes.filter((p) => p.status === 'em_analise').length,
      color: 'bg-blue-50 text-blue-700 border-blue-200',
    },
    {
      status: 'revisao_necessaria',
      count: processes.filter((p) => p.status === 'revisao_necessaria').length,
      color: 'bg-red-50 text-red-700 border-red-200',
    },
    {
      status: 'pronto_conferencia',
      count: processes.filter((p) => p.status === 'pronto_conferencia').length,
      color: 'bg-green-50 text-green-700 border-green-200',
    },
    {
      status: 'concluido',
      count: processes.filter((p) => p.status === 'concluido').length,
      color: 'bg-purple-50 text-purple-700 border-purple-200',
    },
  ]

  return (
    <div className="page-container">
      {/* Header */}
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Dashboard — Processos</h1>
          <p className="mt-1 text-sm text-gray-500">
            Gerencie e acompanhe todos os processos do tabelionato
          </p>
        </div>
        <Link
          href="/processos/novo"
          className="inline-flex items-center gap-2 px-4 py-2 bg-blue-600 text-white text-sm font-medium rounded-lg hover:bg-blue-700 transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2"
        >
          <DocumentPlusIcon className="h-5 w-5" />
          Novo Processo
        </Link>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4 mb-8">
        {/* Total */}
        <div className="lg:col-span-1 bg-white rounded-xl border border-gray-200 shadow-sm p-4">
          <p className="text-xs font-medium text-gray-500 uppercase tracking-wide">Total</p>
          <p className="mt-1 text-3xl font-bold text-gray-900">{processes.length}</p>
          <p className="text-xs text-gray-400 mt-1">processos</p>
        </div>

        {statusCounts.map(({ status, count, color }) => (
          <div
            key={status}
            className={`bg-white rounded-xl border shadow-sm p-4 ${color.includes('border') ? `border ${color.split(' ').find((c) => c.startsWith('border-'))}` : 'border-gray-200'}`}
          >
            <p className="text-xs font-medium text-gray-500 uppercase tracking-wide truncate">
              {STATUS_LABELS[status]}
            </p>
            <p className={`mt-1 text-3xl font-bold ${color.split(' ').find((c) => c.startsWith('text-'))}`}>
              {count}
            </p>
            <p className="text-xs text-gray-400 mt-1">processos</p>
          </div>
        ))}
      </div>

      {/* Error */}
      {error && (
        <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg">
          <p className="text-sm text-red-700">{error}</p>
          <button
            onClick={loadProcesses}
            className="mt-2 text-sm text-red-600 underline hover:text-red-800"
          >
            Tentar novamente
          </button>
        </div>
      )}

      {/* Process Table */}
      <div className="bg-white rounded-xl border border-gray-200 shadow-sm">
        <div className="px-6 py-4 border-b border-gray-100">
          <h2 className="text-base font-semibold text-gray-700">Lista de Processos</h2>
        </div>
        <ProcessTable processes={processes} loading={loading} />
      </div>
    </div>
  )
}
