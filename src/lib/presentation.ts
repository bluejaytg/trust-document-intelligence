import type {
  BatchState,
  DocumentState,
  DocumentType,
  MaintenanceCategory,
  PrivacyMode,
  RiskCategory,
} from '@/api/types';

export function formatBatchState(state: BatchState): string {
  const map: Record<BatchState, string> = {
    created: 'Created',
    processing: 'Processing',
    review_required: 'Review Required',
    completed: 'Completed',
    failed: 'Failed',
  };
  return map[state] ?? state;
}

export function formatDocumentState(state: DocumentState): string {
  const map: Record<DocumentState, string> = {
    uploaded: 'Uploaded',
    queued: 'Queued',
    hashing: 'Hashing',
    duplicate: 'Duplicate',
    ocr_processing: 'OCR Processing',
    sanitizing: 'Sanitizing',
    classifying: 'Classifying',
    extracting: 'Extracting',
    validating: 'Validating',
    review_required: 'Review Required',
    completed: 'Completed',
    failed: 'Failed',
  };
  return map[state] ?? state;
}

export function formatDocumentType(type: DocumentType): string {
  const map: Record<DocumentType, string> = {
    invoice: 'Invoice',
    receipt: 'Receipt',
    vendor_statement: 'Vendor Statement',
    vendor_quote: 'Vendor Quote',
    work_order: 'Work Order',
    resident_request: 'Resident Request',
    inspection_report: 'Inspection Report',
    unknown: 'Unknown',
  };
  return map[type] ?? type;
}

export function formatPrivacyMode(mode: PrivacyMode): string {
  const map: Record<PrivacyMode, string> = {
    standard: 'Standard',
    sanitized: 'Sanitized',
    maximum: 'Maximum',
  };
  return map[mode] ?? mode;
}

export function formatMaintenanceCategory(category: MaintenanceCategory): string {
  const map: Record<MaintenanceCategory, string> = {
    maintenance: 'Maintenance',
    plumbing: 'Plumbing',
    electrical: 'Electrical',
    appliance: 'Appliance',
    hvac: 'HVAC',
    fire: 'Fire',
    gas: 'Gas',
    mold: 'Mold',
    security: 'Security',
    structural: 'Structural',
    water_intrusion: 'Water Intrusion',
    other: 'Other',
  };
  return map[category] ?? category;
}

export function formatRiskCategory(category: RiskCategory): string {
  const map: Record<RiskCategory, string> = {
    electrical_power_anomaly: 'Electrical Power Anomaly',
    fire_active_smoke: 'Fire / Active Smoke',
    gas_suspected_leak: 'Gas / Suspected Leak',
    active_mold_microbial: 'Active Mold / Microbial',
    physical_security: 'Physical Security',
    structural_compromise: 'Structural Compromise',
    active_water_intrusion: 'Active Water Intrusion',
    carbon_monoxide_alert: 'Carbon Monoxide Alert',
    sewage_biohazard: 'Sewage / Biohazard',
  };
  return map[category] ?? category;
}

export function formatConfidence(confidence: number): string {
  return `${Math.round(confidence * 100)}%`;
}

export function formatCurrency(amount: number | null): string {
  if (amount === null || amount === undefined) return '—';
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
  }).format(amount);
}

export function formatDateTime(iso: string): string {
  try {
    return new Date(iso).toLocaleString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
    });
  } catch {
    return iso;
  }
}

export function batchStateColor(state: BatchState): string {
  const map: Record<BatchState, string> = {
    created: 'bg-slate-100 text-slate-700 border-slate-200',
    processing: 'bg-blue-50 text-blue-700 border-blue-200',
    review_required: 'bg-amber-50 text-amber-700 border-amber-200',
    completed: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    failed: 'bg-red-50 text-red-700 border-red-200',
  };
  return map[state] ?? 'bg-slate-100 text-slate-700 border-slate-200';
}

export function documentStateColor(state: DocumentState): string {
  const map: Record<DocumentState, string> = {
    uploaded: 'bg-slate-100 text-slate-600 border-slate-200',
    queued: 'bg-slate-100 text-slate-600 border-slate-200',
    hashing: 'bg-blue-50 text-blue-700 border-blue-200',
    duplicate: 'bg-purple-50 text-purple-700 border-purple-200',
    ocr_processing: 'bg-blue-50 text-blue-700 border-blue-200',
    sanitizing: 'bg-blue-50 text-blue-700 border-blue-200',
    classifying: 'bg-blue-50 text-blue-700 border-blue-200',
    extracting: 'bg-blue-50 text-blue-700 border-blue-200',
    validating: 'bg-blue-50 text-blue-700 border-blue-200',
    review_required: 'bg-amber-50 text-amber-700 border-amber-200',
    completed: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    failed: 'bg-red-50 text-red-700 border-red-200',
  };
  return map[state] ?? 'bg-slate-100 text-slate-600 border-slate-200';
}
