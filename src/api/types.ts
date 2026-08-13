export type PrivacyMode = 'standard' | 'sanitized' | 'maximum';

export type BatchState =
  | 'created'
  | 'processing'
  | 'review_required'
  | 'completed'
  | 'failed';

export type DocumentType =
  | 'invoice'
  | 'vendor_quote'
  | 'work_order'
  | 'resident_request'
  | 'inspection_report'
  | 'unknown';

export type DocumentState =
  | 'uploaded'
  | 'queued'
  | 'hashing'
  | 'duplicate'
  | 'ocr_processing'
  | 'sanitizing'
  | 'classifying'
  | 'extracting'
  | 'validating'
  | 'review_required'
  | 'completed'
  | 'failed';

export type MaintenanceCategory =
  | 'maintenance'
  | 'plumbing'
  | 'electrical'
  | 'appliance'
  | 'hvac'
  | 'fire'
  | 'gas'
  | 'mold'
  | 'security'
  | 'structural'
  | 'water_intrusion'
  | 'other';

export type RiskCategory =
  | 'electrical_power_anomaly'
  | 'fire_active_smoke'
  | 'gas_suspected_leak'
  | 'active_mold_microbial'
  | 'physical_security'
  | 'structural_compromise'
  | 'active_water_intrusion'
  | 'carbon_monoxide_alert'
  | 'sewage_biohazard';

export interface BatchCreateRequest {
  privacy_mode: PrivacyMode;
}

export interface Batch {
  batch_id: string;
  state: BatchState;
  privacy_mode: PrivacyMode;
  documents_received: number;
  documents_processed: number;
  documents_failed: number;
  duplicates_detected: number;
  records_requiring_review: number;
  total_pages: number;
  created_at: string;
}

export interface SourceDocument {
  filename: string;
  page_count: number | null;
  sha256: string | null;
}

export interface DocumentView {
  document_id: string;
  batch_id: string;
  state: DocumentState;
  source: SourceDocument;
  document_type: DocumentType;
  privacy_mode: PrivacyMode;
  duplicate_of: string | null;
  review_required: boolean;
  review_reasons: string[];
}

export interface EntityRef {
  external_id: string | null;
  name: string | null;
}

export interface UnitRef {
  external_id: string | null;
  unit_number: string | null;
}

export interface FinancialFields {
  estimated_cost: number | null;
  invoice_amount: number | null;
}

export interface RiskAssessment {
  category: RiskCategory | null;
  hard_stop_candidate: boolean;
}

export interface SecurityAssessment {
  prompt_injection_candidate: boolean;
  prohibited_safety_language: boolean;
}

export interface ConfidenceAssessment {
  overall: number;
  low_confidence_fields: string[];
}

export interface ReviewStatus {
  required: boolean;
  reasons: string[];
  human_reviewed: boolean;
}

export interface NormalizedRecord {
  document_id: string;
  document_type: DocumentType;
  source: SourceDocument;
  property: EntityRef;
  unit: UnitRef;
  resident: EntityRef;
  vendor: EntityRef;
  maintenance_category: MaintenanceCategory | null;
  risk: RiskAssessment;
  security: SecurityAssessment;
  description: string | null;
  external_references: Record<string, string>;
  financial: FinancialFields;
  source_pages: number[];
  privacy_mode: PrivacyMode;
  confidence: ConfidenceAssessment;
  review: ReviewStatus;
}

export interface RecordPatch {
  property_name?: string | null;
  unit_number?: string | null;
  vendor_name?: string | null;
  description?: string | null;
  estimated_cost?: number | null;
  invoice_amount?: number | null;
  maintenance_category?: MaintenanceCategory | null;
  mark_reviewed?: boolean;
}

export interface BatchSummary {
  documents_received: number;
  documents_processed: number;
  duplicates_detected: number;
  records_requiring_review: number;
  total_estimated_cost: number;
  total_invoice_amount: number;
  risk_candidates: number;
  document_types: Record<string, number>;
}

export interface AuditEvent {
  event_id: string;
  batch_id: string;
  document_id: string | null;
  event_type: string;
  actor_subject: string;
  occurred_at: string;
  metadata: Record<string, string | number | boolean | null>;
  previous_hash: string | null;
  event_hash: string;
}

export interface UploadIntentResponse {
  document_id: string;
  object_key: string;
  upload_url: string;
  required_headers: Record<string, string>;
  expires_in_seconds: number;
}

export interface HealthStatus {
  status: string;
  service: string;
}

export interface ApiError {
  status: number;
  message: string;
  detail?: string;
}
