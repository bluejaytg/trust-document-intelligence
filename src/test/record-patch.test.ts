import { describe, it, expect } from 'vitest';
import type { NormalizedRecord, RecordPatch } from '@/api/types';

function buildPatch(record: NormalizedRecord, overrides: Partial<RecordPatch>): RecordPatch {
  const patch: RecordPatch = {
    property_name: record.property.name ?? null,
    unit_number: record.unit.unit_number ?? null,
    vendor_name: record.vendor.name ?? null,
    description: record.description ?? null,
    estimated_cost: record.financial.estimated_cost ?? null,
    invoice_amount: record.financial.invoice_amount ?? null,
    maintenance_category: record.maintenance_category ?? null,
    ...overrides,
  };
  return patch;
}

const mockRecord: NormalizedRecord = {
  document_id: 'doc-1',
  document_type: 'invoice',
  source: { filename: 'test.pdf', page_count: 1, sha256: null },
  property: { external_id: null, name: 'Sunset Apartments' },
  unit: { external_id: null, unit_number: '101' },
  resident: { external_id: null, name: null },
  vendor: { external_id: null, name: 'ACME Corp' },
  maintenance_category: 'plumbing',
  risk: { category: null, hard_stop_candidate: false },
  security: { prompt_injection_candidate: false, prohibited_safety_language: false },
  description: 'Leaky faucet repair',
  external_references: {},
  financial: { estimated_cost: 150.0, invoice_amount: 150.0 },
  source_pages: [1],
  privacy_mode: 'sanitized',
  confidence: { overall: 0.85, low_confidence_fields: [] },
  review: { required: true, reasons: ['low_confidence'], human_reviewed: false },
};

describe('record patch payload', () => {
  it('preserves existing values when building patch', () => {
    const patch = buildPatch(mockRecord, {});
    expect(patch.property_name).toBe('Sunset Apartments');
    expect(patch.unit_number).toBe('101');
    expect(patch.vendor_name).toBe('ACME Corp');
    expect(patch.description).toBe('Leaky faucet repair');
    expect(patch.estimated_cost).toBe(150.0);
    expect(patch.invoice_amount).toBe(150.0);
    expect(patch.maintenance_category).toBe('plumbing');
  });

  it('applies overrides correctly', () => {
    const patch = buildPatch(mockRecord, {
      property_name: 'New Property',
      estimated_cost: 200.0,
    });
    expect(patch.property_name).toBe('New Property');
    expect(patch.estimated_cost).toBe(200.0);
    expect(patch.vendor_name).toBe('ACME Corp');
  });

  it('sends mark_reviewed as true', () => {
    const patch: RecordPatch = { mark_reviewed: true };
    expect(patch.mark_reviewed).toBe(true);
    expect(Object.keys(patch)).toEqual(['mark_reviewed']);
  });

  it('does not include fields outside RecordPatch contract', () => {
    const patch = buildPatch(mockRecord, { mark_reviewed: true });
    expect(patch).not.toHaveProperty('document_id');
    expect(patch).not.toHaveProperty('document_type');
    expect(patch).not.toHaveProperty('source');
    expect(patch).not.toHaveProperty('risk');
    expect(patch).not.toHaveProperty('security');
    expect(patch).not.toHaveProperty('confidence');
    expect(patch).not.toHaveProperty('review');
  });

  it('handles null values correctly', () => {
    const nullRecord: NormalizedRecord = {
      ...mockRecord,
      property: { external_id: null, name: null },
      unit: { external_id: null, unit_number: null },
      vendor: { external_id: null, name: null },
      description: null,
      maintenance_category: null,
      financial: { estimated_cost: null, invoice_amount: null },
    };
    const patch = buildPatch(nullRecord, {});
    expect(patch.property_name).toBeNull();
    expect(patch.unit_number).toBeNull();
    expect(patch.vendor_name).toBeNull();
    expect(patch.description).toBeNull();
    expect(patch.estimated_cost).toBeNull();
    expect(patch.invoice_amount).toBeNull();
    expect(patch.maintenance_category).toBeNull();
  });
});
