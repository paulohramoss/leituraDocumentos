import type { RuleResult } from '@/types'
import { ClipboardDocumentListIcon } from '@heroicons/react/24/outline'

interface PendencyCardProps {
  rule: RuleResult
}

export default function PendencyCard({ rule }: PendencyCardProps) {
  return (
    <div className="border-l-4 border-l-yellow-400 bg-yellow-50 rounded-r-lg p-4 flex gap-3">
      <ClipboardDocumentListIcon className="h-5 w-5 text-yellow-500 flex-shrink-0 mt-0.5" />
      <div className="flex-1 min-w-0">
        <div className="flex flex-wrap items-center gap-2 mb-1">
          <span className="text-sm font-semibold text-yellow-800">{rule.rule_name}</span>
          <span className="text-xs text-gray-500 bg-white rounded-full px-2 py-0.5 ring-1 ring-gray-200">
            {rule.category}
          </span>
        </div>
        <p className="text-sm text-yellow-700">{rule.message}</p>
      </div>
    </div>
  )
}
