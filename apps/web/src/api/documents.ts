import { apiGet, apiPostForm } from '@/api/client';
import type { DocumentView } from '@/api/types';

export async function listDocuments(batchId: string): Promise<DocumentView[]> {
  return apiGet<DocumentView[]>(`/v1/batches/${batchId}/documents`);
}

export async function uploadDocument(batchId: string, file: File): Promise<DocumentView> {
  const formData = new FormData();
  formData.append('file', file);
  return apiPostForm<DocumentView>(`/v1/batches/${batchId}/documents`, formData);
}
