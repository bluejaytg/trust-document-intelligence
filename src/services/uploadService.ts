import { config } from '@/config';
import type { UploadService, UploadResult } from '@/config';
import { apiPost, apiPostForm } from '@/api/client';
import type { DocumentView, UploadIntentResponse } from '@/api/types';
import { uploadDocument } from '@/api/documents';

class LocalUploadService implements UploadService {
  async upload(
    batchId: string,
    file: File,
    _onProgress?: (percent: number) => void
  ): Promise<UploadResult> {
    void _onProgress;
    const doc: DocumentView = await uploadDocument(batchId, file);
    return { document_id: doc.document_id };
  }
}

class AwsUploadService implements UploadService {
  async upload(
    batchId: string,
    file: File,
    onProgress?: (percent: number) => void
  ): Promise<UploadResult> {
    const intent = await apiPost<UploadIntentResponse>(
      `/v1/batches/${batchId}/uploads`,
      { filename: file.name, content_type: 'application/pdf' }
    );

    const headers: Record<string, string> = {
      'Content-Type': 'application/pdf',
      ...intent.required_headers,
    };

    const response = await fetch(intent.upload_url, {
      method: 'PUT',
      headers,
      body: file,
    });
    if (!response.ok) {
      throw new Error(`Document upload failed (${response.status} ${response.statusText})`);
    }

    if (onProgress) onProgress(100);

    return { document_id: intent.document_id };
  }
}

export function createUploadService(): UploadService {
  if (config.uploadMode === 'aws') {
    return new AwsUploadService();
  }
  return new LocalUploadService();
}

export const uploadService = createUploadService();

export { apiPostForm };
