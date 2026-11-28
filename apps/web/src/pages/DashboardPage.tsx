import { Link } from 'react-router-dom';
import {
  ArrowRight,
  CheckCircle2,
  FileSpreadsheet,
  FileText,
  FolderOpen,
  ShieldCheck,
  Sparkles,
  Upload,
} from 'lucide-react';
import { Button } from '@/components/common/Button';
import { Card, CardContent } from '@/components/common/Card';
import { getLastBatchId } from '@/lib/storage';

const valueSteps = [
  {
    icon: FileText,
    label: 'Read',
    description: 'AI turns invoices, receipts, and statements into structured facts.',
  },
  {
    icon: ShieldCheck,
    label: 'Check',
    description: 'Deterministic rules compare invoice numbers, vendors, amounts, and source pages.',
  },
  {
    icon: CheckCircle2,
    label: 'Review',
    description: 'Only exceptions that need attention are surfaced for human review.',
  },
  {
    icon: FileSpreadsheet,
    label: 'Export',
    description: 'Reconciled evidence is ready for CSV or Excel accounting workflows.',
  },
];

export function DashboardPage() {
  const lastBatchId = getLastBatchId();

  return (
    <div className="mx-auto max-w-6xl space-y-8">
      <section className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
        <div className="grid gap-8 p-6 sm:p-8 lg:grid-cols-[1.15fr_0.85fr] lg:p-10">
          <div className="flex flex-col justify-center">
            <div className="mb-4 inline-flex w-fit items-center gap-2 rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold text-slate-700">
              <Sparkles className="h-3.5 w-3.5" />
              Vendor document intelligence for property operations
            </div>

            <h1 className="max-w-3xl text-3xl font-bold tracking-tight text-slate-950 sm:text-4xl">
              Turn vendor paperwork into reconciled, accounting-ready data.
            </h1>

            <p className="mt-4 max-w-2xl text-base leading-7 text-slate-600">
              Upload invoice packets, receipts, and vendor statements. T.R.U.S.T. Document
              Intelligence structures the documents, checks the financial records, surfaces
              exceptions, and prepares clean exports without re-keying the source paperwork.
            </p>

            <div className="mt-5 rounded-xl border border-blue-100 bg-blue-50 p-4">
              <p className="text-sm font-semibold text-slate-900">
                AI reads the documents. Deterministic T.R.U.S.T. checks decide whether the
                financial records match.
              </p>
              <p className="mt-1 text-xs leading-5 text-slate-600">
                The model extracts facts. Matching, exception routing, and reconciliation rules
                are handled separately so AI is not making the financial match decision.
              </p>
            </div>

            <div className="mt-6 flex flex-col gap-3 sm:flex-row">
              <Link to="/sample">
                <Button size="lg" className="w-full sm:w-auto">
                  <Sparkles className="h-4 w-4" />
                  Test Drive Sample Invoice
                </Button>
              </Link>
              <Link to="/batches/new">
                <Button variant="outline" size="lg" className="w-full sm:w-auto">
                  <Upload className="h-4 w-4" />
                  Try Your Own Document
                </Button>
              </Link>
            </div>

            <p className="mt-3 text-xs text-slate-500">
              The sample uses synthetic pre-calculated data. No customer document or AWS
              processing is required to explore it.
            </p>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-slate-50 p-5 sm:p-6">
            <div className="flex items-center justify-between gap-4">
              <div>
                <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                  Example outcome
                </p>
                <p className="mt-1 text-lg font-semibold text-slate-900">
                  Vendor statement reconciliation
                </p>
              </div>
              <div className="rounded-full bg-emerald-100 px-3 py-1 text-xs font-semibold text-emerald-800">
                Matched
              </div>
            </div>

            <div className="mt-5 space-y-3">
              {[
                ['Invoice', 'INV-10482'],
                ['Vendor', 'Coastal Building Supply'],
                ['Property / Job', '214 Kingfisher Lane'],
                ['Invoice amount', '$184.62'],
                ['Statement amount', '$184.62'],
              ].map(([label, value]) => (
                <div
                  key={label}
                  className="flex items-start justify-between gap-4 border-b border-slate-200 pb-3 last:border-0 last:pb-0"
                >
                  <span className="text-sm text-slate-500">{label}</span>
                  <span className="text-right text-sm font-medium text-slate-900">{value}</span>
                </div>
              ))}
            </div>

            <div className="mt-5 flex items-start gap-2 rounded-lg bg-white p-3 text-sm text-slate-700 shadow-sm">
              <CheckCircle2 className="mt-0.5 h-4 w-4 flex-shrink-0 text-emerald-600" />
              <span>
                Vendor, invoice number, and amount agree with the statement. No exception is
                required.
              </span>
            </div>
          </div>
        </div>
      </section>

      {lastBatchId && (
        <Card>
          <CardContent className="py-4">
            <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <p className="text-sm font-medium text-slate-700">Your recent demo batch</p>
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

      <section>
        <div className="mb-4">
          <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
            From paperwork to evidence
          </p>
          <h2 className="mt-1 text-xl font-bold text-slate-900">
            See the useful result before changing your accounting system.
          </h2>
        </div>

        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-4">
          {valueSteps.map((step, index) => {
            const Icon = step.icon;
            return (
              <Card key={step.label}>
                <CardContent className="py-5">
                  <div className="flex items-center justify-between">
                    <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-slate-100">
                      <Icon className="h-4 w-4 text-slate-700" />
                    </div>
                    <span className="text-xs font-medium text-slate-400">
                      {String(index + 1).padStart(2, '0')}
                    </span>
                  </div>
                  <p className="mt-3 text-sm font-semibold text-slate-900">{step.label}</p>
                  <p className="mt-1 text-sm leading-6 text-slate-600">{step.description}</p>
                </CardContent>
              </Card>
            );
          })}
        </div>
      </section>

      <section className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <Card>
          <CardContent className="py-5">
            <div className="flex items-center gap-2">
              <ShieldCheck className="h-5 w-5 text-slate-700" />
              <h3 className="text-sm font-semibold text-slate-900">Built for controlled review</h3>
            </div>
            <p className="mt-2 text-sm leading-6 text-slate-600">
              Unknown values stay unknown, unresolved mappings go to review, and the source
              document remains traceable to the structured result.
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="py-5">
            <div className="flex items-center gap-2">
              <FileSpreadsheet className="h-5 w-5 text-slate-700" />
              <h3 className="text-sm font-semibold text-slate-900">Start without an integration</h3>
            </div>
            <p className="mt-2 text-sm leading-6 text-slate-600">
              Use clean CSV or Excel output first. Direct property-management and accounting
              integrations can be added when the workflow proves its value.
            </p>
          </CardContent>
        </Card>
      </section>
    </div>
  );
}
