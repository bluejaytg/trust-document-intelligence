import { Copy, FileText } from 'lucide-react';
import type { DocumentView } from '@/api/types';
import {
  formatDocumentState,
  formatDocumentType,
  formatPrivacyMode,
  documentStateColor,
} from '@/lib/presentation';
import { StatusChip } from '@/components/common/StatusChip';
import { Badge } from '@/components/common/Badge';
interface DocumentsTableProps {
  documents: DocumentView[];
}

export function DocumentsTable({ documents }: DocumentsTableProps) {
  if (documents.length === 0) {
    return (
      <div className="rounded-lg border border-dashed border-slate-300 px-6 py-12 text-center">
        <FileText className="mx-auto h-8 w-8 text-slate-400" />
        <p className="mt-2 text-sm font-medium text-slate-700">No documents uploaded yet</p>
        <p className="mt-1 text-xs text-slate-500">
          Upload PDFs above to start processing
        </p>
      </div>
    );
  }

  return (
    <div className="overflow-x-auto rounded-lg border border-slate-200 bg-white shadow-sm">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-slate-200 bg-slate-50">
            <th className="px-4 py-3 text-left font-medium text-slate-600">File</th>
            <th className="px-4 py-3 text-left font-medium text-slate-600">Type</th>
            <th className="px-4 py-3 text-center font-medium text-slate-600">Pages</th>
            <th className="px-4 py-3 text-left font-medium text-slate-600">Status</th>
            <th className="px-4 py-3 text-left font-medium text-slate-600">Privacy</th>
            <th className="px-4 py-3 text-center font-medium text-slate-600">Review</th>
            <th className="px-4 py-3 text-center font-medium text-slate-600">Duplicate</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100">
          {documents.map((doc) => (
            <tr key={doc.document_id} className="hover:bg-slate-50">
              <td className="px-4 py-3">
                <div className="flex items-center gap-2">
                  <FileText className="h-4 w-4 flex-shrink-0 text-slate-400" />
                  <span className="truncate font-medium text-slate-700">
                    {doc.source.filename}
                  </span>
                </div>
              </td>
              <td className="px-4 py-3 text-slate-600">
                {formatDocumentType(doc.document_type)}
              </td>
              <td className="px-4 py-3 text-center tabular-nums text-slate-600">
                {doc.source.page_count ?? '—'}
              </td>
              <td className="px-4 py-3">
                <StatusChip
                  label={formatDocumentState(doc.state)}
                  className={documentStateColor(doc.state)}
                />
              </td>
              <td className="px-4 py-3 text-slate-600">
                {formatPrivacyMode(doc.privacy_mode)}
              </td>
              <td className="px-4 py-3 text-center">
                {doc.review_required ? (
                  <Badge variant="warning">Required</Badge>
                ) : (
                  <span className="text-slate-400">—</span>
                )}
              </td>
              <td className="px-4 py-3 text-center">
                {doc.duplicate_of ? (
                  <span className="inline-flex items-center gap-1 text-xs text-purple-600">
                    <Copy className="h-3 w-3" />
                    Duplicate
                  </span>
                ) : (
                  <span className="text-slate-400">—</span>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
