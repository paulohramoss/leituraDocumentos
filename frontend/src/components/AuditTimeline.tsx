import type { AuditLog } from '@/types'
import { format, parseISO } from 'date-fns'
import { ptBR } from 'date-fns/locale'
import {
  PlusCircleIcon,
  ArrowUpCircleIcon,
  DocumentArrowUpIcon,
  TrashIcon,
  MagnifyingGlassCircleIcon,
  UserCircleIcon,
  ClockIcon,
} from '@heroicons/react/24/outline'
import clsx from 'clsx'

interface AuditTimelineProps {
  logs: AuditLog[]
}

const ACTION_MAP: Record<string, { label: string; icon: React.ElementType; color: string }> = {
  criar_processo: {
    label: 'Processo criado',
    icon: PlusCircleIcon,
    color: 'bg-green-100 text-green-600',
  },
  atualizar_processo: {
    label: 'Processo atualizado',
    icon: ArrowUpCircleIcon,
    color: 'bg-blue-100 text-blue-600',
  },
  upload_documento: {
    label: 'Documento enviado',
    icon: DocumentArrowUpIcon,
    color: 'bg-indigo-100 text-indigo-600',
  },
  excluir_documento: {
    label: 'Documento excluído',
    icon: TrashIcon,
    color: 'bg-red-100 text-red-600',
  },
  executar_analise: {
    label: 'Análise executada',
    icon: MagnifyingGlassCircleIcon,
    color: 'bg-purple-100 text-purple-600',
  },
  revisao_manual: {
    label: 'Revisão manual registrada',
    icon: UserCircleIcon,
    color: 'bg-yellow-100 text-yellow-600',
  },
}

function getActionInfo(action: string) {
  return (
    ACTION_MAP[action] ?? {
      label: action.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase()),
      icon: ClockIcon,
      color: 'bg-gray-100 text-gray-600',
    }
  )
}

function DetailsView({ details }: { details: Record<string, unknown> }) {
  const entries = Object.entries(details)
  if (entries.length === 0) return null

  return (
    <div className="mt-2 text-xs bg-gray-50 rounded-lg p-2.5 border border-gray-100 space-y-1">
      {entries.map(([key, value]) => (
        <div key={key} className="flex gap-2">
          <span className="font-medium text-gray-500 min-w-[100px] flex-shrink-0">
            {key.replace(/_/g, ' ')}:
          </span>
          <span className="text-gray-700 break-all">
            {typeof value === 'object' ? JSON.stringify(value) : String(value)}
          </span>
        </div>
      ))}
    </div>
  )
}

export default function AuditTimeline({ logs }: AuditTimelineProps) {
  if (logs.length === 0) {
    return (
      <div className="flex flex-col items-center py-16 text-center">
        <ClockIcon className="h-12 w-12 text-gray-300 mb-3" />
        <p className="text-gray-500 font-medium">Nenhum evento de auditoria registrado</p>
        <p className="text-sm text-gray-400 mt-1">
          As ações realizadas neste processo aparecerão aqui.
        </p>
      </div>
    )
  }

  const sorted = [...logs].sort(
    (a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime(),
  )

  return (
    <div className="flow-root">
      <ul className="-mb-8">
        {sorted.map((log, idx) => {
          const { label, icon: Icon, color } = getActionInfo(log.action)
          const isLast = idx === sorted.length - 1

          return (
            <li key={log.id} className="timeline-item">
              <div className="relative pb-8">
                {!isLast && (
                  <span
                    className="timeline-line absolute left-5 top-5 -ml-px h-full w-0.5 bg-gray-200"
                    aria-hidden="true"
                  />
                )}
                <div className="relative flex items-start space-x-3">
                  <div className="flex-shrink-0">
                    <span
                      className={clsx(
                        'flex h-10 w-10 items-center justify-center rounded-full ring-4 ring-white',
                        color,
                      )}
                    >
                      <Icon className="h-5 w-5" />
                    </span>
                  </div>
                  <div className="min-w-0 flex-1 pt-1.5">
                    <p className="text-sm font-medium text-gray-900">{label}</p>
                    <p className="text-xs text-gray-400 mt-0.5">
                      {format(parseISO(log.created_at), "dd/MM/yyyy HH:mm", { locale: ptBR })}
                    </p>
                    {log.details && Object.keys(log.details).length > 0 && (
                      <DetailsView details={log.details} />
                    )}
                  </div>
                </div>
              </div>
            </li>
          )
        })}
      </ul>
    </div>
  )
}
