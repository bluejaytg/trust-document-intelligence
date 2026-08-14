const STORAGE_KEY = 'trust.lastBatchId';

export function rememberBatchId(batchId: string): void {
  try {
    localStorage.setItem(STORAGE_KEY, batchId);
  } catch {
    // localStorage may be unavailable; silently ignore
  }
}

export function getLastBatchId(): string | null {
  try {
    return localStorage.getItem(STORAGE_KEY);
  } catch {
    return null;
  }
}

export function clearLastBatchId(): void {
  try {
    localStorage.removeItem(STORAGE_KEY);
  } catch {
    // silently ignore
  }
}
