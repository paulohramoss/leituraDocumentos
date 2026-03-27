import type { ProcessStatus } from '@/types'
import clsx from 'clsx'

interface StatusBadgeProps {
  status: ProcessStatus
  className?: string
}

export const STATUS_LABELS: Record<ProcessStatus, string> = {
  rascunho: 'Rascunho',
  em_analise: 'Em Análise',
  revisao_necessaria: 'Revisão Necessária',
  pronto_conferencia: 'Pronto p/ Conferência',
  concluido: 'Concluído',
}

const STATUS_COLORS: Record<ProcessStatus, string> = {
  rascunho: 'bg-gray-100 text-gray-700 ring-gray-200',
  em_analise: 'bg-blue-50 text-blue-700 ring-blue-200',
  revisao_necessaria: 'bg-red-50 text-red-700 ring-red-200',
  pronto_conferencia: 'bg-green-50 text-green-700 ring-green-200',
  concluido: 'bg-purple-50 text-purple-700 ring-purple-200',
}

export default function StatusBadge({ status, className }: StatusBadgeProps) {
  return (
    <span
      className={clsx(
        'inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ring-1 ring-inset',
        STATUS_COLORS[status],
        className,
      )}
    >
      {STATUS_LABELS[status]}
    </span>
  )
}
