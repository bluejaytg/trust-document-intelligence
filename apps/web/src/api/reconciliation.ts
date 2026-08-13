import { apiGet, apiGetBlob } from '@/api/client';
import type { ReconciliationSummary } from '@/api/types';

export function getReconciliation(batchId: string): Promise<ReconciliationSummary> {
  return apiGet<ReconciliationSummary>(`/v1/batches/${batchId}/reconciliation`);
}

export async function exportReconciliationCsv(batchId: string): Promise<void> {
  const blob = await apiGetBlob(`/v1/batches/${batchId}/reconciliation/export`);
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = `${batchId}-reconciliation.csv`;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
  URL.revokeObjectURL(url);
}
