import { config } from '@/config';
import type { ApiError } from '@/api/types';

export class HttpError extends Error {
  status: number;
  detail?: string;

  constructor(status: number, message: string, detail?: string) {
    super(message);
    this.name = 'HttpError';
    this.status = status;
    this.detail = detail;
  }
}

function authHeaders(): Record<string, string> {
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
  };
  if (config.apiKey) {
    headers['X-API-Key'] = config.apiKey;
  }
  return headers;
}

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    let detail: string | undefined;
    let message: string;
    try {
      const body = await response.json();
      detail = typeof body.detail === 'string' ? body.detail : JSON.stringify(body.detail ?? body);
      message = detail || response.statusText;
    } catch {
      message = response.statusText || 'Request failed';
    }

    switch (response.status) {
      case 400:
        message = detail || 'Invalid request.';
        break;
      case 401:
        message = 'Authentication configuration problem.';
        break;
      case 404:
        message = detail || 'Batch or record not found.';
        break;
      case 422:
        message = detail || 'Invalid request or document.';
        break;
      case 503:
        message = detail || 'Service unavailable. AWS document processing may not be enabled.';
        break;
      case 500:
        message = 'Server error. Please try again later.';
        break;
      default:
        message = detail || message;
    }

    throw new HttpError(response.status, message, detail);
  }

  return response.json() as Promise<T>;
}

export async function apiGet<T>(path: string): Promise<T> {
  const response = await fetch(`${config.apiBaseUrl}${path}`, {
    method: 'GET',
    headers: authHeaders(),
  });
  return handleResponse<T>(response);
}

export async function apiPost<T>(path: string, body?: unknown): Promise<T> {
  const response = await fetch(`${config.apiBaseUrl}${path}`, {
    method: 'POST',
    headers: authHeaders(),
    body: body ? JSON.stringify(body) : undefined,
  });
  return handleResponse<T>(response);
}

export async function apiPatch<T>(path: string, body: unknown): Promise<T> {
  const response = await fetch(`${config.apiBaseUrl}${path}`, {
    method: 'PATCH',
    headers: authHeaders(),
    body: JSON.stringify(body),
  });
  return handleResponse<T>(response);
}

export async function apiPostForm<T>(path: string, formData: FormData): Promise<T> {
  const headers: Record<string, string> = {};
  if (config.apiKey) {
    headers['X-API-Key'] = config.apiKey;
  }
  const response = await fetch(`${config.apiBaseUrl}${path}`, {
    method: 'POST',
    headers,
    body: formData,
  });
  return handleResponse<T>(response);
}

export async function apiGetBlob(path: string): Promise<Blob> {
  const response = await fetch(`${config.apiBaseUrl}${path}`, {
    method: 'GET',
    headers: authHeaders(),
  });
  if (!response.ok) {
    const error: ApiError = { status: response.status, message: response.statusText };
    throw new HttpError(error.status, error.message);
  }
  return response.blob();
}

export function isNetworkError(error: unknown): boolean {
  if (error instanceof TypeError && error.message.includes('fetch')) {
    return true;
  }
  return false;
}
