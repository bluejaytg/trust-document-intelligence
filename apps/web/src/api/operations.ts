/**
 * Local-development integration adapter for T.R.U.S.T. Engine dispatch APIs.
 *
 * The hosted Bolt demo remains synthetic. Never include the Engine API key,
 * tenant identity headers or real business records in a public Vite build.
 * Production integration requires an authenticated server-side gateway.
 */

export interface DispatchBoardRequest {
  request_id: string;
  property_id: string;
  unit_id: string;
  complaint_text: string;
  category_hint: string | null;
  urgency: string;
  status: string;
  access_status: 'pending' | 'confirmed' | 'unavailable';
  access_windows: string[];
  assigned_worker_id: string | null;
  assigned_worker_name: string | null;
  assignment_id: string | null;
  phone_confirmed: boolean;
  visit_ready: boolean;
  safety_holds: string[];
}

export interface DispatchBoardWorker {
  worker_id: string;
  name: string;
  skills: string[];
  availability_confirmed: boolean;
  available: boolean;
  note: string | null;
}

export interface DispatchBoardResponse {
  open_count: number;
  awaiting_assignment: number;
  awaiting_access: number;
  safety_review: number;
  requests: DispatchBoardRequest[];
  workers: DispatchBoardWorker[];
}

export interface DispatchWorkerCandidate {
  worker_id: string;
  worker_name: string;
  skills: string[];
  active_open_assignments: number;
  reason: string;
}

export interface DispatchCandidatesResponse {
  request_id: string;
  blocked: boolean;
  block_reasons: string[];
  urgent_human_review: boolean;
  candidates: DispatchWorkerCandidate[];
}

export interface DispatchIntakePayload {
  property_id: string;
  unit_id: string;
  caller_name?: string;
  caller_phone?: string;
  source_channel: 'phone';
  complaint_text: string;
  category_hint: string;
  urgency: 'low' | 'normal' | 'high' | 'urgent';
  access_windows: string[];
}

function developmentBaseUrl(): string {
  const configured = (import.meta.env.VITE_OPERATIONS_API_BASE_URL as string | undefined)?.trim();
  if (!configured) {
    throw new Error('Operations API is not configured. The hosted UI remains in fictional demo mode.');
  }
  // The Engine identity model is for isolated development only.
  // Reject accidental use in hosted Bolt, test/staging or production builds.
  if (!import.meta.env.DEV || window.location.hostname !== 'localhost') {
    throw new Error('Direct Engine dispatch API access is disabled outside local development.');
  }
  const url = new URL(configured);
  if (!['localhost', '127.0.0.1'].includes(url.hostname) || url.protocol !== 'http:') {
    throw new Error('The development dispatch API must use local HTTP only.');
  }
  if (url.username || url.password || url.search || url.hash) {
    throw new Error('The dispatch API base URL cannot contain credentials or parameters.');
  }
  return url.href.replace(/\/$/, '');
}

async function request<T>(path: string, method: 'GET' | 'POST', payload?: unknown): Promise<T> {
  const response = await fetch(developmentBaseUrl() + path, {
    method,
    headers: { 'Content-Type': 'application/json' },
    body: payload === undefined ? undefined : JSON.stringify(payload),
    credentials: 'omit',
    cache: 'no-store',
  });
  if (!response.ok) {
    throw new Error('Dispatch API request failed: HTTP ' + response.status);
  }
  return response.json() as Promise<T>;
}

export const operationsDevApi = {
  getBoard(): Promise<DispatchBoardResponse> {
    return request('/v1/dispatch/board', 'GET');
  },
  createPhoneRequest(input: DispatchIntakePayload): Promise<{ request_id: string }> {
    return request('/v1/dispatch/requests', 'POST', input);
  },
  recordAccess(
    requestId: string, status: 'pending' | 'confirmed' | 'unavailable', accessWindows: string[]
  ): Promise<{ request_id: string; status: string; access_windows: string[] }> {
    return request('/v1/dispatch/requests/' + encodeURIComponent(requestId) + '/access', 'POST', {
      status, access_windows: accessWindows,
    });
  },
  confirmAvailability(workerId: string, available: boolean, note = ''): Promise<unknown> {
    return request('/v1/dispatch/workers/' + encodeURIComponent(workerId) + '/availability', 'POST', {
      available, note,
    });
  },
  getCandidates(requestId: string): Promise<DispatchCandidatesResponse> {
    return request('/v1/dispatch/requests/' + encodeURIComponent(requestId) + '/candidates', 'GET');
  },
  assign(requestId: string, workerId: string, notes: string): Promise<{ assignment_id: string }> {
    return request('/v1/dispatch/requests/' + encodeURIComponent(requestId) + '/assign', 'POST', {
      worker_id: workerId, dispatch_notes: notes,
    });
  },
  recordPhoneConfirmation(assignmentId: string): Promise<{ phone_confirmed: boolean }> {
    return request(
      '/v1/dispatch/assignments/' + encodeURIComponent(assignmentId) + '/phone-confirmation',
      'POST', { confirmed: true }
    );
  },
};
