import { apiGetBlob } from '@/api/client';

export function buildExportUrl(batchId: string, format: 'xlsx' | 'csv'): string {
  const base = import.meta.env.VITE_API_BASE_URL?.replace(/\/$/, '') ?? '';
  return `${base}/v1/batches/${batchId}/export?format=${format}`;
}

export async function exportBatch(batchId: string, format: 'xlsx' | 'csv'): Promise<void> {
  const blob = await apiGetBlob(`/v1/batches/${batchId}/export?format=${format}`);
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = `${batchId}.${format === 'xlsx' ? 'xlsx' : 'csv'}`;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}
