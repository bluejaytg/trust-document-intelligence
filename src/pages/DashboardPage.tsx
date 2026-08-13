import { Link } from 'react-router-dom';
import {
  FilePlus2,
  ShieldCheck,
  FileText,
  Eye,
  Download,
  ScrollText,
  ArrowRight,
  FolderOpen,
} from 'lucide-react';
import { Button } from '@/components/common/Button';
import { Card, CardContent } from '@/components/common/Card';
import { getLastBatchId } from '@/lib/storage';

const flowSteps = [
  { icon: FilePlus2, label: 'Create Batch', description: 'Choose privacy mode and start a new processing batch.' },
  { icon: FileText, label: 'Upload PDFs', description: 'Drag and drop invoices, work orders, and inspection reports.' },
  { icon: ShieldCheck, label: 'Processing', description: 'Hashing, deduplication, sanitization, classification, and extraction.' },
  { icon: Eye, label: 'Review', description: 'Inspect normalized records, correct fields, and mark reviewed.' },
  { icon: Download, label: 'Export', description: 'Download normalized data as Excel or CSV.' },
];

export function DashboardPage() {
  const lastBatchId = getLastBatchId();

  return (
    <div className="mx-auto max-w-5xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Overview</h1>
        <p className="mt-1 text-sm text-slate-600">
          Privacy-aware document intelligence for property operations.
        </p>
      </div>

      <Card>
        <CardContent className="py-6">
          <div className="flex flex-col items-start gap-4 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <h2 className="text-lg font-semibold text-slate-900">
                Start processing documents
              </h2>
              <p className="mt-1 text-sm text-slate-600">
                Create a new batch to upload and process PDFs through the T.R.U.S.T. pipeline.
              </p>
            </div>
            <Link to="/batches/new">
              <Button size="lg">
                <FilePlus2 className="h-4 w-4" />
                Start New Batch
              </Button>
            </Link>
          </div>
        </CardContent>
      </Card>

      {lastBatchId && (
        <Card>
          <CardContent className="py-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-slate-700">Recent Batch</p>
                <p className="mt-0.5 font-mono text-xs text-slate-500">{lastBatchId}</p>
              </div>
              <Link to={`/batches/${lastBatchId}`}>
                <Button variant="outline" size="sm">
                  <FolderOpen className="h-4 w-4" />
                  Open Batch
                  <ArrowRight className="h-3 w-3" />
                </Button>
              </Link>
            </div>
          </CardContent>
        </Card>
      )}

      <div>
        <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-slate-500">
          Processing Flow
        </h2>
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-5">
          {flowSteps.map((step, index) => {
            const Icon = step.icon;
            return (
              <div
                key={step.label}
                className="rounded-lg border border-slate-200 bg-white p-4 shadow-sm"
              >
                <div className="flex items-center gap-2">
                  <div className="flex h-8 w-8 items-center justify-center rounded-md bg-slate-100">
                    <Icon className="h-4 w-4 text-slate-600" />
                  </div>
                  <span className="text-xs font-medium text-slate-400">
                    {String(index + 1).padStart(2, '0')}
                  </span>
                </div>
                <p className="mt-2 text-sm font-semibold text-slate-900">{step.label}</p>
                <p className="mt-1 text-xs text-slate-500">{step.description}</p>
              </div>
            );
          })}
        </div>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <Card>
          <CardContent className="py-4">
            <div className="flex items-center gap-2">
              <ShieldCheck className="h-5 w-5 text-slate-600" />
              <h3 className="text-sm font-semibold text-slate-900">Privacy Posture</h3>
            </div>
            <p className="mt-2 text-sm text-slate-600">
              Documents are sanitized according to your selected privacy mode before
              structured extraction. Sensitive resident identifiers are redacted in
              sanitized mode, with additional aliasing in maximum mode.
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="py-4">
            <div className="flex items-center gap-2">
              <ScrollText className="h-5 w-5 text-slate-600" />
              <h3 className="text-sm font-semibold text-slate-900">Audit Trail</h3>
            </div>
            <p className="mt-2 text-sm text-slate-600">
              Every batch operation is recorded in an append-only audit trail with
              hash-chained events. Review the full operational trace for any batch.
            </p>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
