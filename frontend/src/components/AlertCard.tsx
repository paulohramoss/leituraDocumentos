import type { RuleResult, Severity } from '@/types'
import {
  InformationCircleIcon,
  ExclamationTriangleIcon,
  ExclamationCircleIcon,
  ShieldExclamationIcon,
} from '@heroicons/react/24/outline'
import clsx from 'clsx'

interface AlertCardProps {
  rule: RuleResult
}

const SEVERITY_STYLES: Record<Severity, {
  border: string
  bg: string
  text: string
  iconColor: string
}> = {
  info: {
    border: 'border-l-blue-400',
    bg: 'bg-blue-50',
    text: 'text-blue-800',
    iconColor: 'text-blue-500',
  },
  pendencia: {
    border: 'border-l-yellow-400',
    bg: 'bg-yellow-50',
    text: 'text-yellow-800',
    iconColor: 'text-yellow-500',
  },
  alerta: {
    border: 'border-l-orange-400',
    bg: 'bg-orange-50',
    text: 'text-orange-800',
    iconColor: 'text-orange-500',
  },
  critico: {
    border: 'border-l-red-500',
    bg: 'bg-red-50',
    text: 'text-red-800',
    iconColor: 'text-red-500',
  },
}

const SEVERITY_LABELS: Record<Severity, string> = {
  info: 'Informação',
  pendencia: 'Pendência',
  alerta: 'Alerta',
  critico: 'Crítico',
}

function SeverityIcon({ severity }: { severity: Severity }) {
  const cls = clsx('h-5 w-5 flex-shrink-0', SEVERITY_STYLES[severity].iconColor)
  switch (severity) {
    case 'info':
      return <InformationCircleIcon className={cls} />
    case 'pendencia':
      return <ExclamationTriangleIcon className={cls} />
    case 'alerta':
      return <ExclamationCircleIcon className={cls} />
    case 'critico':
      return <ShieldExclamationIcon className={cls} />
  }
}

export default function AlertCard({ rule }: AlertCardProps) {
  const styles = SEVERITY_STYLES[rule.severity]

  return (
    <div
      className={clsx(
        'border-l-4 rounded-r-lg p-4 flex gap-3',
        styles.border,
        styles.bg,
      )}
    >
      <SeverityIcon severity={rule.severity} />
      <div className="flex-1 min-w-0">
        <div className="flex flex-wrap items-center gap-2 mb-1">
          <span className={clsx('text-sm font-semibold', styles.text)}>
            {rule.rule_name}
          </span>
          <span
            className={clsx(
              'inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium',
              styles.bg,
              styles.text,
              'ring-1 ring-inset ring-current ring-opacity-20',
            )}
          >
            {SEVERITY_LABELS[rule.severity]}
          </span>
          <span className="text-xs text-gray-500 bg-white rounded-full px-2 py-0.5 ring-1 ring-gray-200">
            {rule.category}
          </span>
        </div>
        <p className={clsx('text-sm', styles.text)}>{rule.message}</p>
      </div>
    </div>
  )
}
