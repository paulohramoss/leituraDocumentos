'use client'

import Link from 'next/link'
import { format, parseISO } from 'date-fns'
import { ptBR } from 'date-fns/locale'
import type { ProcessListItem } from '@/types'
import StatusBadge from '@/components/ui/StatusBadge'
import { FolderOpenIcon, EyeIcon } from '@heroicons/react/24/outline'

interface ProcessTableProps {
  processes: ProcessListItem[]
  loading: boolean
}

export default function ProcessTable({ processes, loading }: ProcessTableProps) {
  if (loading) {
    return (
      <div className="px-6 py-12 flex justify-center">
        <div className="flex items-center gap-3 text-gray-500">
          <svg
            className="h-5 w-5 animate-spin text-blue-500"
            xmlns="http://www.w3.org/2000/svg"
            fill="none"
            viewBox="0 0 24 24"
          >
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z" />
          </svg>
          <span className="text-sm">Carregando processos...</span>
        </div>
      </div>
    )
  }

  if (processes.length === 0) {
    return (
      <div className="px-6 py-16 flex flex-col items-center text-center">
        <FolderOpenIcon className="h-12 w-12 text-gray-300 mb-3" />
        <p className="text-gray-500 font-medium">Nenhum processo encontrado</p>
        <p className="text-sm text-gray-400 mt-1">
          Crie um novo processo para começar a triagem documental.
        </p>
      </div>
    )
  }

  return (
    <div className="overflow-x-auto">
      <table className="min-w-full divide-y divide-gray-100">
        <thead>
          <tr className="bg-gray-50">
            <th className="px-6 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">
              Protocolo
            </th>
            <th className="px-6 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">
              Requerente
            </th>
            <th className="px-6 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">
              Tipo de Ato
            </th>
            <th className="px-6 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">
              Status
            </th>
            <th className="px-6 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">
              Criado em
            </th>
            <th className="px-6 py-3 text-center text-xs font-semibold text-gray-500 uppercase tracking-wider">
              Docs
            </th>
            <th className="px-6 py-3 text-right text-xs font-semibold text-gray-500 uppercase tracking-wider">
              Ações
            </th>
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-100 bg-white">
          {processes.map((process) => (
            <tr key={process.id} className="hover:bg-gray-50 transition-colors">
              <td className="px-6 py-4">
                <span className="text-sm font-mono font-medium text-gray-900">
                  {process.protocol_number}
                </span>
              </td>
              <td className="px-6 py-4">
                <span className="text-sm text-gray-900 font-medium">
                  {process.applicant_name}
                </span>
              </td>
              <td className="px-6 py-4">
                <span className="text-sm text-gray-600">{process.act_type || '—'}</span>
              </td>
              <td className="px-6 py-4">
                <StatusBadge status={process.status} />
              </td>
              <td className="px-6 py-4">
                <span className="text-sm text-gray-500">
                  {format(parseISO(process.created_at), "dd/MM/yyyy", { locale: ptBR })}
                </span>
              </td>
              <td className="px-6 py-4 text-center">
                <span className="inline-flex items-center justify-center h-6 w-6 rounded-full bg-gray-100 text-xs font-semibold text-gray-700">
                  {process.documents_count}
                </span>
              </td>
              <td className="px-6 py-4 text-right">
                <Link
                  href={`/processos/${process.id}`}
                  className="inline-flex items-center gap-1.5 text-sm font-medium text-blue-600 hover:text-blue-800 transition-colors"
                >
                  <EyeIcon className="h-4 w-4" />
                  Ver detalhes
                </Link>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
