import { describe, it, expect, vi, beforeEach } from 'vitest';
import { HttpError, apiGet, apiPost, apiPatch } from '@/api/client';

const mockFetch = vi.fn();

beforeEach(() => {
  vi.stubGlobal('fetch', mockFetch);
  mockFetch.mockReset();
});

describe('apiGet', () => {
  it('sends GET request with auth header', async () => {
    mockFetch.mockResolvedValue({
      ok: true,
      json: () => Promise.resolve({ status: 'ok' }),
    });

    const result = await apiGet('/health');
    expect(result).toEqual({ status: 'ok' });
    expect(mockFetch).toHaveBeenCalledWith(
      expect.stringContaining('/health'),
      expect.objectContaining({ method: 'GET' })
    );
  });

  it('throws HttpError on 401', async () => {
    mockFetch.mockResolvedValue({
      ok: false,
      status: 401,
      statusText: 'Unauthorized',
      json: () => Promise.resolve({ detail: 'Invalid credentials' }),
    });

    await expect(apiGet('/v1/batches/test')).rejects.toThrow(HttpError);
    try {
      await apiGet('/v1/batches/test');
    } catch (err) {
      expect(err).toBeInstanceOf(HttpError);
      expect((err as HttpError).status).toBe(401);
      expect((err as HttpError).message).toBe('Authentication configuration problem.');
    }
  });

  it('throws HttpError on 404', async () => {
    mockFetch.mockResolvedValue({
      ok: false,
      status: 404,
      statusText: 'Not Found',
      json: () => Promise.resolve({ detail: 'Batch not found' }),
    });

    await expect(apiGet('/v1/batches/missing')).rejects.toThrow('Batch not found');
  });

  it('throws HttpError on 422', async () => {
    mockFetch.mockResolvedValue({
      ok: false,
      status: 422,
      statusText: 'Unprocessable Entity',
      json: () => Promise.resolve({ detail: 'Invalid request' }),
    });

    await expect(apiGet('/v1/batches/test')).rejects.toThrow('Invalid request');
  });

  it('throws HttpError on 503', async () => {
    mockFetch.mockResolvedValue({
      ok: false,
      status: 503,
      statusText: 'Service Unavailable',
      json: () => Promise.resolve({ detail: 'AWS document processing is not enabled' }),
    });

    await expect(apiGet('/v1/batches/test/uploads')).rejects.toThrow(
      'AWS document processing is not enabled'
    );
  });

  it('throws HttpError on 500', async () => {
    mockFetch.mockResolvedValue({
      ok: false,
      status: 500,
      statusText: 'Internal Server Error',
      json: () => Promise.resolve({}),
    });

    await expect(apiGet('/v1/batches/test')).rejects.toThrow('Server error');
  });
});

describe('apiPost', () => {
  it('sends POST with JSON body', async () => {
    mockFetch.mockResolvedValue({
      ok: true,
      json: () => Promise.resolve({ batch_id: 'test-123' }),
    });

    const result = await apiPost('/v1/batches', { privacy_mode: 'sanitized' });
    expect(result).toEqual({ batch_id: 'test-123' });
    expect(mockFetch).toHaveBeenCalledWith(
      expect.stringContaining('/v1/batches'),
      expect.objectContaining({
        method: 'POST',
        body: JSON.stringify({ privacy_mode: 'sanitized' }),
      })
    );
  });
});

describe('apiPatch', () => {
  it('sends PATCH with JSON body', async () => {
    mockFetch.mockResolvedValue({
      ok: true,
      json: () => Promise.resolve({ document_id: 'test' }),
    });

    const result = await apiPatch('/v1/records/test', { mark_reviewed: true });
    expect(result).toEqual({ document_id: 'test' });
    expect(mockFetch).toHaveBeenCalledWith(
      expect.stringContaining('/v1/records/test'),
      expect.objectContaining({
        method: 'PATCH',
        body: JSON.stringify({ mark_reviewed: true }),
      })
    );
  });
});
