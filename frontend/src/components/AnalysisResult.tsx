import type { AnalysisResult as AnalysisResultType } from '@/types'
import AlertCard from '@/components/AlertCard'
import PendencyCard from '@/components/PendencyCard'
import { InformationCircleIcon, CheckCircleIcon, SparklesIcon } from '@heroicons/react/24/outline'
import clsx from 'clsx'

interface AnalysisResultProps {
  result: AnalysisResultType | null
  loading: boolean
}

const STATUS_SUGERIDO_STYLES: Record<string, { bg: string; text: string; ring: string }> = {
  rascunho: { bg: 'bg-gray-100', text: 'text-gray-700', ring: 'ring-gray-300' },
  em_analise: { bg: 'bg-blue-100', text: 'text-blue-700', ring: 'ring-blue-300' },
  revisao_necessaria: { bg: 'bg-red-100', text: 'text-red-700', ring: 'ring-red-300' },
  pronto_conferencia: { bg: 'bg-green-100', text: 'text-green-700', ring: 'ring-green-300' },
  concluido: { bg: 'bg-purple-100', text: 'text-purple-700', ring: 'ring-purple-300' },
}

const STATUS_LABELS: Record<string, string> = {
  rascunho: 'Rascunho',
  em_analise: 'Em Análise',
  revisao_necessaria: 'Revisão Necessária',
  pronto_conferencia: 'Pronto p/ Conferência',
  concluido: 'Concluído',
}

export default function AnalysisResult({ result, loading }: AnalysisResultProps) {
  if (loading) {
    return (
      <div className="flex flex-col items-center py-16 text-center">
        <svg
          className="h-8 w-8 animate-spin text-blue-500 mb-4"
          fill="none"
          viewBox="0 0 24 24"
        >
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z" />
        </svg>
        <p className="text-gray-600 font-medium">Processando análise...</p>
        <p className="text-sm text-gray-400 mt-1">Isso pode levar alguns instantes.</p>
      </div>
    )
  }

  if (!result) {
    return (
      <div className="flex flex-col items-center py-16 text-center">
        <SparklesIcon className="h-12 w-12 text-gray-300 mb-3" />
        <p className="text-gray-500 font-medium">Análise não executada ainda</p>
        <p className="text-sm text-gray-400 mt-1">
          Clique em "Processar Análise" para iniciar a triagem automática.
        </p>
      </div>
    )
  }

  const styles = STATUS_SUGERIDO_STYLES[result.status_sugerido] ?? STATUS_SUGERIDO_STYLES['rascunho']
  const label = STATUS_LABELS[result.status_sugerido] ?? result.status_sugerido

  const totalIssues =
    result.pendencias.length + result.alertas.length + result.inconsistencias.length

  return (
    <div className="space-y-6">
      {/* Status sugerido */}
      <div className="flex flex-col sm:flex-row sm:items-center gap-4 p-4 bg-gray-50 rounded-xl border border-gray-200">
        <div>
          <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-1">
            Status Sugerido pela IA
          </p>
          <span
            className={clsx(
              'inline-flex items-center rounded-full px-4 py-1.5 text-sm font-semibold ring-2',
              styles.bg,
              styles.text,
              styles.ring,
            )}
          >
            {label}
          </span>
        </div>
        {result.proxima_acao && (
          <div className="flex items-start gap-2 flex-1 sm:border-l sm:border-gray-200 sm:pl-4">
            <InformationCircleIcon className="h-5 w-5 text-blue-400 flex-shrink-0 mt-0.5" />
            <div>
              <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-1">
                Próxima Ação Recomendada
              </p>
              <p className="text-sm text-gray-700">{result.proxima_acao}</p>
            </div>
          </div>
        )}
      </div>

      {totalIssues === 0 ? (
        <div className="flex items-center gap-3 p-4 bg-green-50 border border-green-200 rounded-xl">
          <CheckCircleIcon className="h-6 w-6 text-green-500 flex-shrink-0" />
          <div>
            <p className="text-sm font-semibold text-green-700">Nenhuma pendência ou alerta encontrado</p>
            <p className="text-xs text-green-600 mt-0.5">A análise automática não identificou problemas neste processo.</p>
          </div>
        </div>
      ) : (
        <>
          {/* Pendências */}
          {result.pendencias.length > 0 && (
            <section>
              <div className="flex items-center gap-2 mb-3">
                <h3 className="text-sm font-semibold text-gray-700">Pendências</h3>
                <span className="inline-flex items-center rounded-full bg-yellow-100 text-yellow-700 px-2 py-0.5 text-xs font-medium">
                  {result.pendencias.length}
                </span>
              </div>
              <div className="space-y-2">
                {result.pendencias.map((rule) => (
                  <PendencyCard key={rule.id} rule={rule} />
                ))}
              </div>
            </section>
          )}

          {/* Alertas */}
          {result.alertas.length > 0 && (
            <section>
              <div className="flex items-center gap-2 mb-3">
                <h3 className="text-sm font-semibold text-gray-700">Alertas</h3>
                <span className="inline-flex items-center rounded-full bg-orange-100 text-orange-700 px-2 py-0.5 text-xs font-medium">
                  {result.alertas.length}
                </span>
              </div>
              <div className="space-y-2">
                {result.alertas.map((rule) => (
                  <AlertCard key={rule.id} rule={rule} />
                ))}
              </div>
            </section>
          )}

          {/* Inconsistências */}
          {result.inconsistencias.length > 0 && (
            <section>
              <div className="flex items-center gap-2 mb-3">
                <h3 className="text-sm font-semibold text-gray-700">Inconsistências</h3>
                <span className="inline-flex items-center rounded-full bg-red-100 text-red-700 px-2 py-0.5 text-xs font-medium">
                  {result.inconsistencias.length}
                </span>
              </div>
              <div className="space-y-2">
                {result.inconsistencias.map((rule) => (
                  <AlertCard key={rule.id} rule={{ ...rule, severity: 'critico' }} />
                ))}
              </div>
            </section>
          )}
        </>
      )}
    </div>
  )
}
