import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { createBatch, getBatch, getBatchSummary, getBatchAudit } from '@/api/batches';
import { listDocuments } from '@/api/documents';
import { listRecords, patchRecord } from '@/api/records';
import { getReconciliation } from '@/api/reconciliation';
import { checkHealth } from '@/api/health';
import { config } from '@/config';
import type { BatchCreateRequest, RecordPatch } from '@/api/types';

const CLOUD_POLL_INTERVAL_MS = 3000;

export function useHealth() {
  return useQuery({
    queryKey: ['health'],
    queryFn: checkHealth,
    refetchInterval: 30000,
    retry: 2,
    staleTime: 25000,
  });
}

export function useCreateBatch() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload: BatchCreateRequest) => createBatch(payload),
    onSuccess: (batch) => {
      queryClient.setQueryData(['batch', batch.batch_id], batch);
    },
  });
}

export function useBatch(batchId: string | undefined) {
  return useQuery({
    queryKey: ['batch', batchId],
    queryFn: () => getBatch(batchId!),
    enabled: !!batchId,
    refetchInterval: (query) => {
      const data = query.state.data;
      if (data && (data.state === 'processing' || data.state === 'created')) {
        return CLOUD_POLL_INTERVAL_MS;
      }
      return false;
    },
  });
}

export function useBatchSummary(batchId: string | undefined) {
  return useQuery({
    queryKey: ['batch-summary', batchId],
    queryFn: () => getBatchSummary(batchId!),
    enabled: !!batchId,
    refetchInterval: (query) => {
      if (config.uploadMode === 'aws') return CLOUD_POLL_INTERVAL_MS;
      const data = query.state.data;
      if (data && data.documents_processed < data.documents_received) {
        return CLOUD_POLL_INTERVAL_MS;
      }
      return false;
    },
  });
}

export function useDocuments(batchId: string | undefined) {
  return useQuery({
    queryKey: ['documents', batchId],
    queryFn: () => listDocuments(batchId!),
    enabled: !!batchId,
    refetchInterval: (query) => {
      if (config.uploadMode === 'aws') return CLOUD_POLL_INTERVAL_MS;
      const data = query.state.data;
      if (data && data.some((d) => isProcessing(d.state))) {
        return CLOUD_POLL_INTERVAL_MS;
      }
      return false;
    },
  });
}

function isProcessing(state: string): boolean {
  return ['uploaded', 'queued', 'hashing', 'ocr_processing', 'sanitizing', 'classifying', 'extracting', 'validating'].includes(state);
}

export function useRecords(batchId: string | undefined) {
  return useQuery({
    queryKey: ['records', batchId],
    queryFn: () => listRecords(batchId!),
    enabled: !!batchId,
    refetchInterval: (query) => {
      if (config.uploadMode === 'aws') return CLOUD_POLL_INTERVAL_MS;
      const data = query.state.data;
      if (data && data.some((r) => !r.review.human_reviewed && r.review.required)) {
        return 5000;
      }
      return false;
    },
  });
}

export function useReconciliation(batchId: string | undefined) {
  return useQuery({
    queryKey: ['reconciliation', batchId],
    queryFn: () => getReconciliation(batchId!),
    enabled: !!batchId,
    refetchInterval: config.uploadMode === 'aws' ? CLOUD_POLL_INTERVAL_MS : false,
  });
}

export function usePatchRecord() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ documentId, patch }: { documentId: string; patch: RecordPatch }) =>
      patchRecord(documentId, patch),
    onSuccess: (updatedRecord, variables) => {
      queryClient.setQueryData(['records', undefined], (old: unknown) => {
        if (!Array.isArray(old)) return old;
        return old.map((r: unknown) => {
          if (typeof r === 'object' && r !== null && 'document_id' in r && (r as { document_id: string }).document_id === variables.documentId) {
            return updatedRecord;
          }
          return r;
        });
      });
      queryClient.invalidateQueries({ queryKey: ['records'] });
      queryClient.invalidateQueries({ queryKey: ['batch-summary'] });
      queryClient.invalidateQueries({ queryKey: ['batch'] });
      queryClient.invalidateQueries({ queryKey: ['reconciliation'] });
    },
  });
}

export function useAuditTrail(batchId: string | undefined) {
  return useQuery({
    queryKey: ['audit', batchId],
    queryFn: () => getBatchAudit(batchId!),
    enabled: !!batchId,
  });
}
