import { describe, it, expect, vi, beforeEach } from 'vitest';
import { uploadService } from '@/services/uploadService';
import type { DocumentView } from '@/api/types';

const mockFetch = vi.fn();

beforeEach(() => {
  vi.stubGlobal('fetch', mockFetch);
  mockFetch.mockReset();
});

describe('LocalUploadService', () => {
  it('uploads a file and returns document_id', async () => {
    const mockDoc: DocumentView = {
      document_id: 'doc-123',
      batch_id: 'batch-456',
      state: 'uploaded',
      source: { filename: 'test.pdf', page_count: 1, sha256: null },
      document_type: 'unknown',
      privacy_mode: 'sanitized',
      duplicate_of: null,
      review_required: false,
      review_reasons: [],
    };

    mockFetch.mockResolvedValue({
      ok: true,
      json: () => Promise.resolve(mockDoc),
    });

    const file = new File(['test content'], 'test.pdf', { type: 'application/pdf' });
    const result = await uploadService.upload('batch-456', file);

    expect(result.document_id).toBe('doc-123');
    expect(mockFetch).toHaveBeenCalledWith(
      expect.stringContaining('/v1/batches/batch-456/documents'),
      expect.objectContaining({ method: 'POST' })
    );
  });

  it('throws on upload failure', async () => {
    mockFetch.mockResolvedValue({
      ok: false,
      status: 422,
      statusText: 'Unprocessable Entity',
      json: () => Promise.resolve({ detail: 'Only PDF uploads are accepted' }),
    });

    const file = new File(['test content'], 'test.txt', { type: 'text/plain' });
    await expect(uploadService.upload('batch-456', file)).rejects.toThrow();
  });
});
