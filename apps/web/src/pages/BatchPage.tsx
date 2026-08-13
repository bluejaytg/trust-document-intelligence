import { useParams, Link } from 'react-router-dom';
import {
  ArrowLeft,
  Download,
  FileSpreadsheet,
  Loader2,
  ClipboardCheck,
  ScrollText,
} from 'lucide-react';
import { useBatch, useBatchSummary, useDocuments, useReconciliation } from '@/hooks/queries';
import { formatBatchState, formatPrivacyMode, formatDateTime, batchStateColor, formatCurrency } from '@/lib/presentation';
import { StatusChip } from '@/components/common/StatusChip';
import { KpiCard } from '@/components/common/KpiCard';
import { Button } from '@/components/common/Button';
import { UploadPanel } from '@/components/batches/UploadPanel';
import { DocumentsTable } from '@/components/documents/DocumentsTable';
import { ReconciliationPanel } from '@/components/reconciliation/ReconciliationPanel';
import { Spinner } from '@/components/common/Spinner';
import { ErrorBanner } from '@/components/common/ErrorBanner';
import { exportBatch } from '@/api/exports';
import { exportReconciliationCsv } from '@/api/reconciliation';
import { useState } from 'react';
import { rememberBatchId } from '@/lib/storage';

export function BatchPage() {
  const { batchId } = useParams<{ batchId: string }>();
  const [exporting, setExporting] = useState<'xlsx' | 'csv' | 'reconciliation' | null>(null);
  const [exportError, setExportError] = useState<string | null>(null);

  const batchQuery = useBatch(batchId);
  const summaryQuery = useBatchSummary(batchId);
  const documentsQuery = useDocuments(batchId);
  const reconciliationQuery = useReconciliation(batchId);

  if (batchId) {
    rememberBatchId(batchId);
  }

  if (batchQuery.isLoading) {
    return (
      <div className="flex items-center justify-center py-12">
        <Spinner className="h-6 w-6 text-slate-400" />
      </div>
    );
  }

  if (batchQuery.isError || !batchQuery.data) {
    return (
      <div className="space-y-4">
        <Link to="/" className="inline-flex items-center gap-1 text-sm text-slate-500 hover:text-slate-700">
          <ArrowLeft className="h-4 w-4" />
          Back to Overview
        </Link>
        <ErrorBanner message="Batch not found. It may have been deleted or the ID is invalid." />
      </div>
    );
  }

  const batch = batchQuery.data;
  const summary = summaryQuery.data;
  const documents = documentsQuery.data ?? [];

  const handleExport = async (format: 'xlsx' | 'csv') => {
    setExportError(null);
    setExporting(format);
    try {
      await exportBatch(batchId!, format);
    } catch (err) {
      setExportError(err instanceof Error ? err.message : 'Export failed');
    } finally {
      setExporting(null);
    }
  };

  const handleReconciliationExport = async () => {
    setExportError(null);
    setExporting('reconciliation');
    try {
      await exportReconciliationCsv(batchId!);
    } catch (err) {
      setExportError(err instanceof Error ? err.message : 'Reconciliation export failed');
    } finally {
      setExporting(null);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <Link to="/" className="inline-flex items-center gap-1 text-sm text-slate-500 hover:text-slate-700">
          <ArrowLeft className="h-4 w-4" />
          Back to Overview
        </Link>
        <div className="mt-3 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <div className="flex items-center gap-3">
              <h1 className="text-xl font-bold text-slate-900">Batch Workspace</h1>
              <StatusChip label={formatBatchState(batch.state)} className={batchStateColor(batch.state)} />
            </div>
            <p className="mt-1 font-mono text-xs text-slate-500">{batch.batch_id}</p>
            <p className="mt-1 text-xs text-slate-500">Created {formatDateTime(batch.created_at)} · {formatPrivacyMode(batch.privacy_mode)} privacy</p>
          </div>
          <div className="flex items-center gap-2">
            <Link to={`/batches/${batchId}/review`}>
              <Button variant="outline" size="sm"><ClipboardCheck className="h-4 w-4" />Review Queue</Button>
            </Link>
            <Link to={`/batches/${batchId}/audit`}>
              <Button variant="outline" size="sm"><ScrollText className="h-4 w-4" />Audit Trail</Button>
            </Link>
          </div>
        </div>
      </div>

      {exportError && <ErrorBanner message={exportError} />}

      <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-7">
        <KpiCard label="Received" value={summary?.documents_received ?? batch.documents_received} />
        <KpiCard label="Processed" value={summary?.documents_processed ?? batch.documents_processed} variant={summary?.documents_processed === summary?.documents_received && (summary?.documents_received ?? 0) > 0 ? 'success' : 'default'} />
        <KpiCard label="Review Required" value={summary?.records_requiring_review ?? batch.records_requiring_review} variant={(summary?.records_requiring_review ?? batch.records_requiring_review) > 0 ? 'warning' : 'default'} />
        <KpiCard label="Duplicates" value={summary?.duplicates_detected ?? batch.duplicates_detected} />
        <KpiCard label="Risk Candidates" value={summary?.risk_candidates ?? 0} variant={(summary?.risk_candidates ?? 0) > 0 ? 'danger' : 'default'} />
        <KpiCard label="Est. Cost" value={summary ? formatCurrency(summary.total_estimated_cost) : '—'} />
        <KpiCard label="Invoice Total" value={summary ? formatCurrency(summary.total_invoice_amount) : '—'} />
      </div>

      {summary && Object.keys(summary.document_types).length > 0 && (
        <div className="flex flex-wrap items-center gap-2">
          <span className="text-xs font-medium text-slate-500">Document Types:</span>
          {Object.entries(summary.document_types).map(([type, count]) => (
            <span key={type} className="inline-flex items-center rounded-md bg-slate-100 px-2 py-0.5 text-xs font-medium text-slate-700">{type}: {count}</span>
          ))}
        </div>
      )}

      <UploadPanel
        batchId={batchId!}
        onUploadComplete={() => {
          documentsQuery.refetch();
          batchQuery.refetch();
          summaryQuery.refetch();
          reconciliationQuery.refetch();
        }}
      />

      {reconciliationQuery.data && (
        <div className="space-y-3">
          <div className="flex justify-end">
            <Button variant="outline" size="sm" onClick={handleReconciliationExport} disabled={exporting !== null || reconciliationQuery.data.entries.length === 0}>
              {exporting === 'reconciliation' ? <Loader2 className="h-4 w-4 animate-spin" /> : <Download className="h-4 w-4" />}
              Export Reconciliation CSV
            </Button>
          </div>
          <ReconciliationPanel summary={reconciliationQuery.data} />
        </div>
      )}

      <div>
        <div className="mb-3 flex items-center justify-between">
          <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-500">Documents</h2>
          <div className="flex items-center gap-2">
            <Button variant="outline" size="sm" onClick={() => handleExport('xlsx')} disabled={exporting !== null}>
              {exporting === 'xlsx' ? <Loader2 className="h-4 w-4 animate-spin" /> : <FileSpreadsheet className="h-4 w-4" />}
              Export Excel
            </Button>
            <Button variant="outline" size="sm" onClick={() => handleExport('csv')} disabled={exporting !== null}>
              {exporting === 'csv' ? <Loader2 className="h-4 w-4 animate-spin" /> : <Download className="h-4 w-4" />}
              Export CSV
            </Button>
          </div>
        </div>
        {documentsQuery.isLoading ? (
          <div className="flex items-center justify-center py-8"><Spinner className="h-5 w-5 text-slate-400" /></div>
        ) : (
          <DocumentsTable documents={documents} />
        )}
      </div>
    </div>
  );
}
