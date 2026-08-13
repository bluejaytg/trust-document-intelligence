import { describe, it, expect, vi, beforeEach } from 'vitest';
import { exportBatch, buildExportUrl } from '@/api/exports';

const mockFetch = vi.fn();
const mockCreateObjectURL = vi.fn();
const mockRevokeObjectURL = vi.fn();

beforeEach(() => {
  vi.stubGlobal('fetch', mockFetch);
  vi.stubGlobal('URL', {
    ...URL,
    createObjectURL: mockCreateObjectURL,
    revokeObjectURL: mockRevokeObjectURL,
  });
  mockFetch.mockReset();
  mockCreateObjectURL.mockReset();
  mockRevokeObjectURL.mockReset();
  mockCreateObjectURL.mockReturnValue('blob:test-url');
});

describe('buildExportUrl', () => {
  it('builds correct xlsx export URL', () => {
    const url = buildExportUrl('batch-123', 'xlsx');
    expect(url).toContain('/v1/batches/batch-123/export?format=xlsx');
  });

  it('builds correct csv export URL', () => {
    const url = buildExportUrl('batch-123', 'csv');
    expect(url).toContain('/v1/batches/batch-123/export?format=csv');
  });
});

describe('exportBatch', () => {
  it('downloads a blob and triggers file download', async () => {
    const blob = new Blob(['test'], { type: 'text/csv' });
    mockFetch.mockResolvedValue({
      ok: true,
      blob: () => Promise.resolve(blob),
    });

    await exportBatch('batch-123', 'csv');

    expect(mockFetch).toHaveBeenCalledWith(
      expect.stringContaining('/v1/batches/batch-123/export?format=csv'),
      expect.objectContaining({ method: 'GET' })
    );
    expect(mockCreateObjectURL).toHaveBeenCalledWith(blob);
    expect(mockRevokeObjectURL).toHaveBeenCalledWith('blob:test-url');
  });

  it('throws on non-ok response', async () => {
    mockFetch.mockResolvedValue({
      ok: false,
      status: 404,
      statusText: 'Not Found',
    });

    await expect(exportBatch('batch-123', 'csv')).rejects.toThrow();
  });
});
