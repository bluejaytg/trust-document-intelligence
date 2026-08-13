import { apiGet, apiPatch } from '@/api/client';
import type { NormalizedRecord, RecordPatch } from '@/api/types';

export async function listRecords(batchId: string): Promise<NormalizedRecord[]> {
  return apiGet<NormalizedRecord[]>(`/v1/batches/${batchId}/records`);
}

export async function patchRecord(
  documentId: string,
  patch: RecordPatch
): Promise<NormalizedRecord> {
  return apiPatch<NormalizedRecord>(`/v1/records/${documentId}`, patch);
}
