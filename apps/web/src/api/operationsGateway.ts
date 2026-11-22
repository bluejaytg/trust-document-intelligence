/**
 * Bearer-authenticated operations gateway client.
 *
 * Intended for a future configured OIDC login flow. Never store tokens in
 * source files, Vite environment variables, or localStorage. The UI's
 * fictional demo remains the default until an identity provider is chosen.
 */

import type {
  DispatchBoardResponse,
  DispatchCandidatesResponse,
  DispatchIntakePayload,
} from './operations';

export interface OperationsGatewayOptions {
  baseUrl: string;
  getAccessToken: () => Promise<string>;
  timeoutMs?: number;
}

function assertGatewayAddress(input: string): string {
  const url = new URL(input);
  const isLocal = ['localhost', '127.0.0.1'].includes(url.hostname);
  if (url.protocol !== 'https:' && !(import.meta.env.DEV && isLocal && url.protocol === 'http:')) {
    throw new Error('Operations gateway requires HTTPS outside localhost development.');
  }
  if (url.username || url.password || url.search || url.hash) {
    throw new Error('Operations gateway address must not contain credentials or query parameters.');
  }
  return url.href.replace(/\/$/, '');
}

export function createOperationsGateway(options: OperationsGatewayOptions) {
  const baseUrl = assertGatewayAddress(options.baseUrl);
  const timeoutMs = Math.min(Math.max(options.timeoutMs ?? 12000, 1000), 30000);

  async function exchange<T>(path: string, method: 'GET' | 'POST', body?: unknown): Promise<T> {
    const token = (await options.getAccessToken()).trim();
    if (!token) {
      throw new Error('Sign in to the operations gateway before using connected mode.');
    }

    const response = await fetch(baseUrl + '/v1/operations' + path, {
      method,
      signal: AbortSignal.timeout(timeoutMs),
      credentials: 'omit',
      cache: 'no-store',
      headers: {
        Authorization: 'Bearer ' + token,
        'Content-Type': 'application/json',
      },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
    if (!response.ok) {
      const type = response.status === 401 ? 'Authentication expired'
        : response.status === 403 ? 'Your account does not have permission'
        : response.status === 503 ? 'Operations gateway is unavailable'
        : 'Operations request failed (' + response.status + ')';
      throw new Error(type);
    }
    return response.json() as Promise<T>;
  }

  const id = encodeURIComponent;

  return {
    getBoard: () => exchange<DispatchBoardResponse>('/board', 'GET'),
    createPhoneRequest: (input: DispatchIntakePayload) =>
      exchange<{ request_id: string }>('/requests', 'POST', input),
    recordAccess: (requestId: string, status: 'pending' | 'confirmed' | 'unavailable',
      accessWindows: string[]) => exchange('/requests/' + id(requestId) + '/access', 'POST', {
      status, access_windows: accessWindows,
    }),
    confirmAvailability: (workerId: string, available: boolean, note = '') =>
      exchange('/workers/' + id(workerId) + '/availability', 'POST', { available, note }),
    getCandidates: (requestId: string) =>
      exchange<DispatchCandidatesResponse>('/requests/' + id(requestId) + '/candidates', 'GET'),
    assign: (requestId: string, workerId: string, notes = '') =>
      exchange<{ assignment_id: string }>(
        '/requests/' + id(requestId) + '/assign', 'POST',
        { worker_id: workerId, dispatch_notes: notes }
      ),
    recordPhoneConfirmation: (assignmentId: string) =>
      exchange('/assignments/' + id(assignmentId) + '/phone-confirmation', 'POST', {
        confirmed: true,
      }),
    createWorker: (worker: {
      display_name: string;
      phone: string;
      skills: string[];
    }) => exchange<{ worker_id: string }>('/workers', 'POST', worker),
  };
}
