import { describe, it, expect } from 'vitest';
import {
  formatBatchState,
  formatDocumentState,
  formatDocumentType,
  formatPrivacyMode,
  formatMaintenanceCategory,
  formatRiskCategory,
  formatConfidence,
  formatCurrency,
  batchStateColor,
  documentStateColor,
} from '@/lib/presentation';

describe('presentation helpers', () => {
  it('formats batch states', () => {
    expect(formatBatchState('created')).toBe('Created');
    expect(formatBatchState('review_required')).toBe('Review Required');
    expect(formatBatchState('completed')).toBe('Completed');
    expect(formatBatchState('failed')).toBe('Failed');
  });

  it('formats document states', () => {
    expect(formatDocumentState('uploaded')).toBe('Uploaded');
    expect(formatDocumentState('ocr_processing')).toBe('OCR Processing');
    expect(formatDocumentState('review_required')).toBe('Review Required');
    expect(formatDocumentState('completed')).toBe('Completed');
  });

  it('formats document types', () => {
    expect(formatDocumentType('invoice')).toBe('Invoice');
    expect(formatDocumentType('vendor_quote')).toBe('Vendor Quote');
    expect(formatDocumentType('work_order')).toBe('Work Order');
    expect(formatDocumentType('resident_request')).toBe('Resident Request');
    expect(formatDocumentType('inspection_report')).toBe('Inspection Report');
    expect(formatDocumentType('unknown')).toBe('Unknown');
  });

  it('formats privacy modes', () => {
    expect(formatPrivacyMode('standard')).toBe('Standard');
    expect(formatPrivacyMode('sanitized')).toBe('Sanitized');
    expect(formatPrivacyMode('maximum')).toBe('Maximum');
  });

  it('formats maintenance categories', () => {
    expect(formatMaintenanceCategory('maintenance')).toBe('Maintenance');
    expect(formatMaintenanceCategory('water_intrusion')).toBe('Water Intrusion');
    expect(formatMaintenanceCategory('hvac')).toBe('HVAC');
    expect(formatMaintenanceCategory('other')).toBe('Other');
  });

  it('formats risk categories', () => {
    expect(formatRiskCategory('electrical_power_anomaly')).toBe('Electrical Power Anomaly');
    expect(formatRiskCategory('fire_active_smoke')).toBe('Fire / Active Smoke');
    expect(formatRiskCategory('gas_suspected_leak')).toBe('Gas / Suspected Leak');
    expect(formatRiskCategory('active_water_intrusion')).toBe('Active Water Intrusion');
    expect(formatRiskCategory('carbon_monoxide_alert')).toBe('Carbon Monoxide Alert');
    expect(formatRiskCategory('sewage_biohazard')).toBe('Sewage / Biohazard');
  });

  it('formats confidence as percentage', () => {
    expect(formatConfidence(0.0)).toBe('0%');
    expect(formatConfidence(0.5)).toBe('50%');
    expect(formatConfidence(1.0)).toBe('100%');
    expect(formatConfidence(0.85)).toBe('85%');
  });

  it('formats currency', () => {
    expect(formatCurrency(null)).toBe('—');
    expect(formatCurrency(0)).toBe('$0.00');
    expect(formatCurrency(1234.56)).toBe('$1,234.56');
  });

  it('returns color classes for batch states', () => {
    expect(batchStateColor('created')).toContain('slate');
    expect(batchStateColor('completed')).toContain('emerald');
    expect(batchStateColor('failed')).toContain('red');
    expect(batchStateColor('review_required')).toContain('amber');
  });

  it('returns color classes for document states', () => {
    expect(documentStateColor('completed')).toContain('emerald');
    expect(documentStateColor('failed')).toContain('red');
    expect(documentStateColor('review_required')).toContain('amber');
    expect(documentStateColor('processing' as never)).toContain('slate');
  });
});
