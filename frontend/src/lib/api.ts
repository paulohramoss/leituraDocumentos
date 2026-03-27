import axios from 'axios'
import type {
  Process,
  ProcessListItem,
  Document,
  AnalysisResult,
  AuditLog,
  ManualReview,
  ManualReviewCreate,
} from '@/types'

export interface ProcessCreate {
  applicant_name: string
  act_type?: string
  notes?: string
  protocol_number?: string
}

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
})

// ── Processes ──────────────────────────────────────────────────────────────

export const getProcesses = async (
  skip = 0,
  limit = 100,
): Promise<ProcessListItem[]> => {
  const { data } = await api.get<ProcessListItem[]>('/processes', {
    params: { skip, limit },
  })
  return data
}

export const getProcess = async (id: string): Promise<Process> => {
  const { data } = await api.get<Process>(`/processes/${id}`)
  return data
}

export const createProcess = async (payload: ProcessCreate): Promise<Process> => {
  const { data } = await api.post<Process>('/processes', payload)
  return data
}

export const updateProcess = async (
  id: string,
  payload: Partial<ProcessCreate>,
): Promise<Process> => {
  const { data } = await api.patch<Process>(`/processes/${id}`, payload)
  return data
}

export const deleteProcess = async (id: string): Promise<void> => {
  await api.delete(`/processes/${id}`)
}

export const submitManualReview = async (
  id: string,
  payload: ManualReviewCreate,
): Promise<ManualReview> => {
  const { data } = await api.post<ManualReview>(
    `/processes/${id}/manual-review`,
    payload,
  )
  return data
}

// ── Documents ──────────────────────────────────────────────────────────────

export const uploadDocument = async (
  processId: string,
  file: File,
): Promise<Document> => {
  const formData = new FormData()
  formData.append('file', file)
  const { data } = await api.post<Document>(
    `/processes/${processId}/documents`,
    formData,
    { headers: { 'Content-Type': 'multipart/form-data' } },
  )
  return data
}

export const deleteDocument = async (docId: string): Promise<void> => {
  await api.delete(`/documents/${docId}`)
}

export const getDocuments = async (processId: string): Promise<Document[]> => {
  const { data } = await api.get<Document[]>(`/processes/${processId}/documents`)
  return data
}

// ── Analysis ───────────────────────────────────────────────────────────────

export const runAnalysis = async (processId: string): Promise<AnalysisResult> => {
  const { data } = await api.post<AnalysisResult>(
    `/processes/${processId}/analyze`,
  )
  return data
}

export const getAnalysisResult = async (
  processId: string,
): Promise<AnalysisResult> => {
  const { data } = await api.get<AnalysisResult>(
    `/processes/${processId}/analysis`,
  )
  return data
}

// ── Audit ──────────────────────────────────────────────────────────────────

export const getAuditLogs = async (processId: string): Promise<AuditLog[]> => {
  const { data } = await api.get<AuditLog[]>(`/processes/${processId}/audit`)
  return data
}

export default api
