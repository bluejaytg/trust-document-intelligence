import type { PrivacyMode, UploadIntentResponse } from '@/api/types';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;
const API_KEY = import.meta.env.VITE_API_KEY;
export const UPLOAD_MODE = (import.meta.env.VITE_UPLOAD_MODE ?? 'local') as 'local' | 'aws';

if (!API_BASE_URL) {
  throw new Error('VITE_API_BASE_URL is required. Set it in your .env file.');
}

try {
  new URL(API_BASE_URL);
} catch {
  throw new Error(`VITE_API_BASE_URL is not a valid URL: "${API_BASE_URL}"`);
}

export const config = {
  apiBaseUrl: API_BASE_URL.replace(/\/$/, ''),
  apiKey: API_KEY || undefined,
  uploadMode: UPLOAD_MODE,
} as const;

export const PRIVACY_MODES: PrivacyMode[] = ['standard', 'sanitized', 'maximum'];

export const DEFAULT_PRIVACY_MODE: PrivacyMode = 'sanitized';

export type UploadMode = 'local' | 'aws';

export interface UploadResult {
  document_id: string;
}

export interface UploadService {
  upload(batchId: string, file: File, onProgress?: (percent: number) => void): Promise<UploadResult>;
}

export type { UploadIntentResponse };
