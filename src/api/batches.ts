import { apiGet, apiPost } from '@/api/client';
import type { Batch, BatchCreateRequest, BatchSummary, AuditEvent } from '@/api/types';

export async function createBatch(payload: BatchCreateRequest): Promise<Batch> {
  return apiPost<Batch>('/v1/batches', payload);
}

export async function getBatch(batchId: string): Promise<Batch> {
  return apiGet<Batch>(`/v1/batches/${batchId}`);
}

export async function getBatchSummary(batchId: string): Promise<BatchSummary> {
  return apiGet<BatchSummary>(`/v1/batches/${batchId}/summary`);
}

export async function getBatchAudit(batchId: string): Promise<AuditEvent[]> {
  return apiGet<AuditEvent[]>(`/v1/batches/${batchId}/audit`);
}
