export type ProcessStatus =
  | 'rascunho'
  | 'em_analise'
  | 'revisao_necessaria'
  | 'pronto_conferencia'
  | 'concluido'

export type DocumentType =
  | 'rg'
  | 'cpf'
  | 'cnh'
  | 'certidao_casamento'
  | 'comprovante_endereco'
  | 'procuracao_anterior'
  | 'outros'

export type LegibilityStatus =
  | 'pendente'
  | 'legivel'
  | 'baixa_legibilidade'
  | 'ilegivel'

export type Severity = 'info' | 'pendencia' | 'alerta' | 'critico'

export interface ExtractedField {
  id: string
  document_id: string
  field_name: string
  field_value: string
  confidence: number
  source_fragment?: string
}

export interface Document {
  id: string
  process_id: string
  file_name: string
  file_path: string
  mime_type: string
  uploaded_at: string
  detected_type?: DocumentType
  text_content?: string
  legibility_status: LegibilityStatus
  extracted_fields: ExtractedField[]
}

export interface RuleResult {
  id: string
  process_id: string
  rule_name: string
  severity: Severity
  category: string
  message: string
  created_at: string
}

export interface AuditLog {
  id: string
  process_id: string
  action: string
  details?: Record<string, unknown>
  created_at: string
}

export interface ManualReview {
  id: string
  process_id: string
  reviewer_name: string
  notes?: string
  reviewed_at: string
  final_status: string
}

export interface Process {
  id: string
  protocol_number: string
  applicant_name: string
  act_type: string
  status: ProcessStatus
  created_at: string
  updated_at: string
  notes?: string
  documents: Document[]
  rule_results: RuleResult[]
  manual_reviews: ManualReview[]
  audit_logs: AuditLog[]
}

export interface ProcessListItem {
  id: string
  protocol_number: string
  applicant_name: string
  status: ProcessStatus
  act_type: string
  created_at: string
  updated_at: string
  documents_count: number
}

export interface AnalysisResult {
  process_id: string
  status_sugerido: string
  documentos_identificados: Document[]
  campos_extraidos: ExtractedField[]
  pendencias: RuleResult[]
  alertas: RuleResult[]
  inconsistencias: RuleResult[]
  proxima_acao: string
}

export interface ManualReviewCreate {
  reviewer_name: string
  notes?: string
  final_status: string
}
