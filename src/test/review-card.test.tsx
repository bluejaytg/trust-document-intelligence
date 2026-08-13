import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen } from '@testing-library/react';
import { ReviewCard } from '@/components/review/ReviewCard';
import type { NormalizedRecord } from '@/api/types';

const baseRecord: NormalizedRecord = {
  document_id: 'doc-1',
  document_type: 'invoice',
  source: { filename: 'invoice-001.pdf', page_count: 2, sha256: 'abc123' },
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
  source_pages: [1, 2],
  privacy_mode: 'sanitized',
  confidence: { overall: 0.85, low_confidence_fields: [] },
  review: { required: true, reasons: ['low_confidence'], human_reviewed: false },
};

const noop = () => {};

beforeEach(() => {
  vi.clearAllMocks();
});

describe('ReviewCard rendering', () => {
  it('renders document filename and type', () => {
    render(
      <ReviewCard
        record={baseRecord}
        onSave={noop}
        onMarkReviewed={noop}
        isSaving={false}
        isMarkingReviewed={false}
      />
    );
    expect(screen.getByText('invoice-001.pdf')).toBeInTheDocument();
    expect(screen.getByText('Invoice')).toBeInTheDocument();
  });

  it('shows review required badge', () => {
    render(
      <ReviewCard
        record={baseRecord}
        onSave={noop}
        onMarkReviewed={noop}
        isSaving={false}
        isMarkingReviewed={false}
      />
    );
    expect(screen.getByText('Review Required')).toBeInTheDocument();
  });

  it('shows review reasons', () => {
    render(
      <ReviewCard
        record={baseRecord}
        onSave={noop}
        onMarkReviewed={noop}
        isSaving={false}
        isMarkingReviewed={false}
      />
    );
    expect(screen.getByText('low_confidence')).toBeInTheDocument();
  });

  it('renders hard stop warning when risk.hard_stop_candidate is true', () => {
    const record: NormalizedRecord = {
      ...baseRecord,
      risk: { category: 'gas_suspected_leak', hard_stop_candidate: true },
    };
    render(
      <ReviewCard
        record={record}
        onSave={noop}
        onMarkReviewed={noop}
        isSaving={false}
        isMarkingReviewed={false}
      />
    );
    expect(screen.getByText('Potential Safety Hard Stop — Human Review Required')).toBeInTheDocument();
    expect(screen.getByText('Gas / Suspected Leak')).toBeInTheDocument();
  });

  it('renders security warning for prompt injection', () => {
    const record: NormalizedRecord = {
      ...baseRecord,
      security: { prompt_injection_candidate: true, prohibited_safety_language: false },
    };
    render(
      <ReviewCard
        record={record}
        onSave={noop}
        onMarkReviewed={noop}
        isSaving={false}
        isMarkingReviewed={false}
      />
    );
    expect(screen.getByText('Suspicious document instructions detected')).toBeInTheDocument();
    expect(screen.getByText('Prompt injection candidate detected')).toBeInTheDocument();
  });

  it('renders security warning for prohibited safety language', () => {
    const record: NormalizedRecord = {
      ...baseRecord,
      security: { prompt_injection_candidate: false, prohibited_safety_language: true },
    };
    render(
      <ReviewCard
        record={record}
        onSave={noop}
        onMarkReviewed={noop}
        isSaving={false}
        isMarkingReviewed={false}
      />
    );
    expect(screen.getByText('Suspicious document instructions detected')).toBeInTheDocument();
    expect(screen.getByText('Prohibited safety language detected')).toBeInTheDocument();
  });

  it('shows Save Corrections and Mark Reviewed buttons', () => {
    render(
      <ReviewCard
        record={baseRecord}
        onSave={noop}
        onMarkReviewed={noop}
        isSaving={false}
        isMarkingReviewed={false}
      />
    );
    expect(screen.getByText('Save Corrections')).toBeInTheDocument();
    expect(screen.getByText('Mark Reviewed')).toBeInTheDocument();
  });

  it('shows confidence percentage', () => {
    render(
      <ReviewCard
        record={baseRecord}
        onSave={noop}
        onMarkReviewed={noop}
        isSaving={false}
        isMarkingReviewed={false}
      />
    );
    expect(screen.getByText(/85%/)).toBeInTheDocument();
  });

  it('shows reviewed badge when human_reviewed is true', () => {
    const record: NormalizedRecord = {
      ...baseRecord,
      review: { required: true, reasons: [], human_reviewed: true },
    };
    render(
      <ReviewCard
        record={record}
        onSave={noop}
        onMarkReviewed={noop}
        isSaving={false}
        isMarkingReviewed={false}
      />
    );
    expect(screen.getByText('Reviewed')).toBeInTheDocument();
  });
});
