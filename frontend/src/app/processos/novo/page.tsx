'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import { createProcess } from '@/lib/api'
import type { ProcessCreate } from '@/lib/api'
import Button from '@/components/ui/Button'
import { ArrowLeftIcon, InformationCircleIcon } from '@heroicons/react/24/outline'
import Link from 'next/link'

const ACT_TYPES = [
  'Procuração',
  'Escritura de Compra e Venda',
  'Reconhecimento de Firma',
  'Autenticação de Documentos',
  'Ata Notarial',
  'Testamento',
  'Inventário',
  'Divórcio',
  'Outros',
]

export default function NovoProcessoPage() {
  const router = useRouter()

  const [form, setForm] = useState<ProcessCreate>({
    applicant_name: '',
    act_type: 'Procuração',
    notes: '',
    protocol_number: '',
  })
  const [errors, setErrors] = useState<Partial<Record<keyof ProcessCreate, string>>>({})
  const [loading, setLoading] = useState(false)
  const [apiError, setApiError] = useState<string | null>(null)

  const validate = (): boolean => {
    const newErrors: Partial<Record<keyof ProcessCreate, string>> = {}
    if (!form.applicant_name.trim()) {
      newErrors.applicant_name = 'Nome do requerente é obrigatório.'
    }
    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!validate()) return

    try {
      setLoading(true)
      setApiError(null)
      const payload: ProcessCreate = {
        applicant_name: form.applicant_name.trim(),
        act_type: form.act_type || 'Procuração',
      }
      if (form.notes?.trim()) payload.notes = form.notes.trim()
      if (form.protocol_number?.trim()) payload.protocol_number = form.protocol_number.trim()

      const created = await createProcess(payload)
      router.push(`/processos/${created.id}`)
    } catch {
      setApiError('Não foi possível criar o processo. Verifique a conexão com o servidor.')
      setLoading(false)
    }
  }

  const handleChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>,
  ) => {
    const { name, value } = e.target
    setForm((prev) => ({ ...prev, [name]: value }))
    if (errors[name as keyof ProcessCreate]) {
      setErrors((prev) => ({ ...prev, [name]: undefined }))
    }
  }

  return (
    <div className="page-container max-w-2xl">
      {/* Back link */}
      <div className="mb-6">
        <Link
          href="/"
          className="inline-flex items-center gap-1.5 text-sm text-gray-500 hover:text-gray-700 transition-colors"
        >
          <ArrowLeftIcon className="h-4 w-4" />
          Voltar ao Dashboard
        </Link>
      </div>

      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Novo Processo</h1>
        <p className="mt-1 text-sm text-gray-500">
          Preencha as informações abaixo para iniciar um novo processo de triagem documental.
        </p>
      </div>

      <div className="bg-white rounded-xl border border-gray-200 shadow-sm">
        <form onSubmit={handleSubmit} className="p-6 space-y-6">
          {/* Nome do Requerente */}
          <div>
            <label
              htmlFor="applicant_name"
              className="block text-sm font-medium text-gray-700 mb-1.5"
            >
              Nome do Requerente <span className="text-red-500">*</span>
            </label>
            <input
              id="applicant_name"
              name="applicant_name"
              type="text"
              value={form.applicant_name}
              onChange={handleChange}
              placeholder="Ex: João Silva"
              className={`w-full rounded-lg border px-3 py-2.5 text-sm text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors ${
                errors.applicant_name ? 'border-red-400 bg-red-50' : 'border-gray-300'
              }`}
            />
            {errors.applicant_name && (
              <p className="mt-1 text-xs text-red-600">{errors.applicant_name}</p>
            )}
          </div>

          {/* Tipo de Ato */}
          <div>
            <label
              htmlFor="act_type"
              className="block text-sm font-medium text-gray-700 mb-1.5"
            >
              Tipo de Ato
            </label>
            <select
              id="act_type"
              name="act_type"
              value={form.act_type}
              onChange={handleChange}
              className="w-full rounded-lg border border-gray-300 px-3 py-2.5 text-sm text-gray-900 bg-white focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors"
            >
              {ACT_TYPES.map((type) => (
                <option key={type} value={type}>
                  {type}
                </option>
              ))}
            </select>
          </div>

          {/* Número de Protocolo */}
          <div>
            <label
              htmlFor="protocol_number"
              className="block text-sm font-medium text-gray-700 mb-1.5"
            >
              Número de Protocolo
              <span className="ml-1.5 text-xs font-normal text-gray-400">(opcional)</span>
            </label>
            <input
              id="protocol_number"
              name="protocol_number"
              type="text"
              value={form.protocol_number}
              onChange={handleChange}
              placeholder="Ex: PROT-2024-0001"
              className="w-full rounded-lg border border-gray-300 px-3 py-2.5 text-sm text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors"
            />
            <div className="flex items-center gap-1.5 mt-1.5">
              <InformationCircleIcon className="h-3.5 w-3.5 text-gray-400" />
              <p className="text-xs text-gray-400">
                Deixe em branco para que o sistema gere automaticamente.
              </p>
            </div>
          </div>

          {/* Observações */}
          <div>
            <label
              htmlFor="notes"
              className="block text-sm font-medium text-gray-700 mb-1.5"
            >
              Observações
              <span className="ml-1.5 text-xs font-normal text-gray-400">(opcional)</span>
            </label>
            <textarea
              id="notes"
              name="notes"
              rows={4}
              value={form.notes}
              onChange={handleChange}
              placeholder="Informações adicionais sobre o processo..."
              className="w-full rounded-lg border border-gray-300 px-3 py-2.5 text-sm text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-colors resize-none"
            />
          </div>

          {/* API Error */}
          {apiError && (
            <div className="p-3 bg-red-50 border border-red-200 rounded-lg">
              <p className="text-sm text-red-700">{apiError}</p>
            </div>
          )}

          {/* Submit */}
          <div className="flex items-center justify-end gap-3 pt-2 border-t border-gray-100">
            <Link
              href="/"
              className="inline-flex items-center px-4 py-2 text-sm font-medium text-gray-600 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
            >
              Cancelar
            </Link>
            <Button type="submit" variant="primary" loading={loading}>
              Criar Processo
            </Button>
          </div>
        </form>
      </div>
    </div>
  )
}
