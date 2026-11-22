import { beforeEach, describe, expect, it, vi } from 'vitest';
import { createOperationsGateway } from '@/api/operationsGateway';

const fetchSpy = vi.fn();
beforeEach(() => {
  vi.stubGlobal('fetch', fetchSpy);
  fetchSpy.mockReset();
});

describe('authenticated operations gateway client', () => {
  it('does not call API without an identity-provider token', async () => {
    const gateway = createOperationsGateway({
      baseUrl: 'https://operations.example.test',
      getAccessToken: async () => '',
    });
    await expect(gateway.getBoard()).rejects.toThrow('Sign in');
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it('sends bearer token only to the configured HTTPS gateway', async () => {
    fetchSpy.mockResolvedValue({
      ok: true,
      json: () => Promise.resolve({ open_count: 0, requests: [], workers: [] }),
    });
    const gateway = createOperationsGateway({
      baseUrl: 'https://operations.example.test',
      getAccessToken: async () => 'short-lived-access-token',
    });
    await gateway.getBoard();
    expect(fetchSpy).toHaveBeenCalledWith(
      'https://operations.example.test/v1/operations/board',
      expect.objectContaining({
        method: 'GET',
        credentials: 'omit',
        cache: 'no-store',
        headers: expect.objectContaining({
          Authorization: 'Bearer short-lived-access-token',
        }),
      })
    );
    const call = fetchSpy.mock.calls[0][1];
    expect(call.headers).not.toHaveProperty('X-Tenant-ID');
    expect(call.headers).not.toHaveProperty('X-Actor-ID');
    expect(call.headers).not.toHaveProperty('X-API-Key');
  });

  it('rejects insecure remote transport and embedded credentials', () => {
    expect(() => createOperationsGateway({
      baseUrl: 'http://example.com', getAccessToken: async () => 'token',
    })).toThrow(/HTTPS/);
    expect(() => createOperationsGateway({
      baseUrl: 'https://user:pass@example.com', getAccessToken: async () => 'token',
    })).toThrow(/credentials/);
  });

  it('does not fall back silently to demo data on 401 or 403', async () => {
    fetchSpy.mockResolvedValue({ ok: false, status: 401 });
    const gateway = createOperationsGateway({
      baseUrl: 'https://operations.example.test',
      getAccessToken: async () => 'expired-access-token',
    });
    await expect(gateway.getBoard()).rejects.toThrow('Authentication expired');
    fetchSpy.mockResolvedValue({ ok: false, status: 403 });
    await expect(gateway.getBoard()).rejects.toThrow('permission');
  });

  it('encodes record identifiers in URLs and does not submit identities', async () => {
    fetchSpy.mockResolvedValue({
      ok: true,
      json: () => Promise.resolve({ status: 'confirmed' }),
    });
    const gateway = createOperationsGateway({
      baseUrl: 'https://operations.example.test',
      getAccessToken: async () => 'short-lived-access-token',
    });
    await gateway.recordAccess('uuid/../../other', 'confirmed', ['Monday 9–12']);
    expect(fetchSpy.mock.calls[0][0]).toContain(
      '/requests/uuid%2F..%2F..%2Fother/access'
    );
    expect(fetchSpy.mock.calls[0][1].body).toBe(JSON.stringify({
      status: 'confirmed', access_windows: ['Monday 9–12'],
    }));
  });
});
