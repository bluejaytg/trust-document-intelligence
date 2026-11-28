import { Link } from 'react-router-dom';
import {
  ArrowLeft,
  CheckCircle2,
  FileSpreadsheet,
  FileText,
  ShieldCheck,
  Sparkles,
  Upload,
} from 'lucide-react';
import { Button } from '@/components/common/Button';
import { Card, CardContent } from '@/components/common/Card';

const extractedFields = [
  ['Document type', 'Invoice'],
  ['Vendor', 'Coastal Building Supply'],
  ['Invoice number', 'INV-10482'],
  ['Invoice date', '08/12/2026'],
  ['Property / Job', '214 Kingfisher Lane'],
  ['Buyer', 'Demo Property Operations'],
  ['Subtotal', '$172.54'],
  ['Sales tax', '$12.08'],
  ['Total', '$184.62'],
  ['Source page', '1'],
];

const checks = [
  'Invoice number appears on the vendor statement.',
  'Vendor identity matches the statement vendor.',
  'Invoice total equals the statement amount.',
  'Property / job reference is present.',
];

export function SampleInvoicePage() {
  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <div>
        <Link
          to="/"
          className="mb-3 inline-flex items-center gap-1 text-sm text-slate-500 hover:text-slate-700"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to overview
        </Link>
        <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <div className="inline-flex items-center gap-2 rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold text-slate-700">
              <Sparkles className="h-3.5 w-3.5" />
              Synthetic sample · no AWS processing cost
            </div>
            <h1 className="mt-3 text-2xl font-bold text-slate-900 sm:text-3xl">
              See one invoice become trusted reconciliation evidence.
            </h1>
            <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-600">
              This pre-calculated sample shows the prospect experience without uploading a real
              business document. The left side represents the source invoice. The right side
              shows structured facts and the deterministic financial checks.
            </p>
          </div>
        </div>
      </div>

      <div className="grid gap-5 lg:grid-cols-2">
        <Card>
          <CardContent className="py-5">
            <div className="flex items-center justify-between border-b border-slate-200 pb-4">
              <div className="flex items-center gap-2">
                <FileText className="h-5 w-5 text-slate-700" />
                <div>
                  <p className="text-sm font-semibold text-slate-900">Source invoice</p>
                  <p className="text-xs text-slate-500">sample-invoice.pdf · page 1</p>
                </div>
              </div>
              <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-medium text-slate-600">
                Synthetic
              </span>
            </div>

            <div className="mt-5 min-h-[520px] rounded-lg border border-slate-200 bg-white p-6 shadow-inner">
              <div className="border-b border-slate-200 pb-5">
                <p className="text-xl font-bold tracking-tight text-slate-900">
                  COASTAL BUILDING SUPPLY
                </p>
                <p className="mt-1 text-xs text-slate-500">Vendor invoice · Demo document</p>
              </div>

              <div className="mt-5 grid grid-cols-2 gap-4 text-sm">
                <div>
                  <p className="text-xs uppercase tracking-wide text-slate-400">Invoice</p>
                  <p className="mt-1 font-semibold text-slate-900">INV-10482</p>
                </div>
                <div>
                  <p className="text-xs uppercase tracking-wide text-slate-400">Date</p>
                  <p className="mt-1 font-semibold text-slate-900">08/12/2026</p>
                </div>
                <div className="col-span-2">
                  <p className="text-xs uppercase tracking-wide text-slate-400">Bill to</p>
                  <p className="mt-1 font-semibold text-slate-900">Demo Property Operations</p>
                </div>
                <div className="col-span-2">
                  <p className="text-xs uppercase tracking-wide text-slate-400">Property / Job</p>
                  <p className="mt-1 font-semibold text-slate-900">214 Kingfisher Lane</p>
                </div>
              </div>

              <div className="mt-7 overflow-hidden rounded-lg border border-slate-200">
                <div className="grid grid-cols-[1fr_auto] bg-slate-50 px-4 py-2 text-xs font-semibold uppercase tracking-wide text-slate-500">
                  <span>Description</span>
                  <span>Amount</span>
                </div>
                <div className="grid grid-cols-[1fr_auto] gap-4 border-t border-slate-200 px-4 py-4 text-sm">
                  <span className="text-slate-700">Door hardware and maintenance supplies</span>
                  <span className="font-medium text-slate-900">$172.54</span>
                </div>
              </div>

              <div className="ml-auto mt-6 max-w-xs space-y-2 text-sm">
                <div className="flex justify-between gap-6 text-slate-600">
                  <span>Subtotal</span>
                  <span>$172.54</span>
                </div>
                <div className="flex justify-between gap-6 text-slate-600">
                  <span>Sales tax</span>
                  <span>$12.08</span>
                </div>
                <div className="flex justify-between gap-6 border-t border-slate-200 pt-2 text-base font-bold text-slate-900">
                  <span>Total</span>
                  <span>$184.62</span>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>

        <div className="space-y-5">
          <Card>
            <CardContent className="py-5">
              <div className="flex items-center gap-2">
                <Sparkles className="h-5 w-5 text-blue-700" />
                <div>
                  <p className="text-sm font-semibold text-slate-900">AI-structured facts</p>
                  <p className="text-xs text-slate-500">
                    The model reads and structures the document. It does not decide the match.
                  </p>
                </div>
              </div>

              <div className="mt-4 divide-y divide-slate-200 rounded-lg border border-slate-200">
                {extractedFields.map(([label, value]) => (
                  <div
                    key={label}
                    className="flex items-start justify-between gap-4 px-4 py-3"
                  >
                    <span className="text-sm text-slate-500">{label}</span>
                    <span className="text-right text-sm font-medium text-slate-900">{value}</span>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="py-5">
              <div className="flex items-start justify-between gap-4">
                <div className="flex items-center gap-2">
                  <ShieldCheck className="h-5 w-5 text-emerald-700" />
                  <div>
                    <p className="text-sm font-semibold text-slate-900">
                      Deterministic T.R.U.S.T. checks
                    </p>
                    <p className="text-xs text-slate-500">
                      The financial match is rule-based after extraction.
                    </p>
                  </div>
                </div>
                <span className="rounded-full bg-emerald-100 px-3 py-1 text-xs font-semibold text-emerald-800">
                  Matched
                </span>
              </div>

              <div className="mt-4 space-y-3">
                {checks.map((check) => (
                  <div key={check} className="flex items-start gap-2 text-sm text-slate-700">
                    <CheckCircle2 className="mt-0.5 h-4 w-4 flex-shrink-0 text-emerald-600" />
                    <span>{check}</span>
                  </div>
                ))}
              </div>

              <div className="mt-5 rounded-lg border border-emerald-100 bg-emerald-50 p-4">
                <p className="text-sm font-semibold text-slate-900">No exception required</p>
                <p className="mt-1 text-xs leading-5 text-slate-600">
                  Vendor, invoice number, amount, and property/job evidence satisfy the sample
                  reconciliation rules. The record is ready for export.
                </p>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>

      <section className="rounded-2xl border border-slate-200 bg-slate-950 p-6 text-white sm:p-8">
        <div className="flex flex-col gap-5 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <div className="flex items-center gap-2 text-sm font-semibold text-slate-200">
              <FileSpreadsheet className="h-4 w-4" />
              Ready for the real workflow?
            </div>
            <h2 className="mt-2 text-xl font-bold">
              Try a document you are authorized to process.
            </h2>
            <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-300">
              Create a controlled processing batch, choose a privacy mode, and run the live AWS
              document-intelligence pipeline.
            </p>
          </div>
          <Link to="/batches/new">
            <Button variant="secondary" size="lg" className="w-full lg:w-auto">
              <Upload className="h-4 w-4" />
              Try Your Own Document
            </Button>
          </Link>
        </div>
      </section>
    </div>
  );
}
