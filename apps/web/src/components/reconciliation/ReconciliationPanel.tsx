import type { ReconciliationEntry, ReconciliationSummary } from '@/api/types';
import { formatCurrency } from '@/lib/presentation';

export function ReconciliationPanel({ summary }: { summary: ReconciliationSummary }) {
  const exceptions = summary.entries.filter((entry) => entry.status !== 'matched').length;

  return (
    <section className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
      <div className="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <h2 className="text-base font-semibold text-slate-900">Vendor Reconciliation</h2>
          <p className="mt-1 text-sm text-slate-500">
            Compare extracted invoice and receipt records with vendor statement lines.
          </p>
        </div>
        <span
          className={`w-fit rounded-full px-2 py-0.5 text-xs font-semibold ${
            summary.balanced
              ? 'bg-emerald-50 text-emerald-700'
              : 'bg-amber-50 text-amber-700'
          }`}
        >
          {summary.balanced ? 'Reconciled' : 'Needs review'}
        </span>
      </div>

      <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-5">
        <Metric label="Statement lines" value={summary.statement_transactions} />
        <Metric label="Invoices / receipts" value={summary.invoice_transactions} />
        <Metric label="Matched" value={summary.matched} />
        <Metric label="Exceptions" value={exceptions} />
        <Metric label="Statement total" value={formatCurrency(summary.statement_total)} />
      </div>

      {summary.needs_property_mapping > 0 && (
        <div className="mt-4 rounded-md border border-amber-200 bg-amber-50 px-3 py-2 text-sm text-amber-800">
          {summary.needs_property_mapping} transaction
          {summary.needs_property_mapping === 1 ? '' : 's'} need a property or job mapping.
        </div>
      )}

      {summary.entries.length > 0 && (
        <div className="mt-5 overflow-x-auto">
          <table className="min-w-full divide-y divide-slate-200 text-sm">
            <thead>
              <tr className="text-left text-xs font-semibold uppercase tracking-wide text-slate-500">
                <th className="px-3 py-2">Status</th>
                <th className="px-3 py-2">Invoice</th>
                <th className="px-3 py-2">Property / Job</th>
                <th className="px-3 py-2">Vendor</th>
                <th className="px-3 py-2 text-right">Statement</th>
                <th className="px-3 py-2 text-right">Source</th>
                <th className="px-3 py-2 text-right">Difference</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {summary.entries.map((entry, index) => (
                <ReconciliationRow
                  key={`${entry.invoice_number ?? 'unknown'}-${entry.source_file ?? 'source'}-${index}`}
                  entry={entry}
                />
              ))}
            </tbody>
          </table>
        </div>
      )}

      <p className="mt-4 text-xs text-slate-500">
        Standard CSV is supported. QuickBooks and Quicken-specific CSV mappings are a future
        option and are not enabled in this demo.
      </p>
    </section>
  );
}

function Metric({ label, value }: { label: string; value: string | number }) {
  return (
    <div className="rounded-md bg-slate-50 px-3 py-2">
      <p className="text-xs text-slate-500">{label}</p>
      <p className="mt-1 text-lg font-semibold text-slate-900">{value}</p>
    </div>
  );
}

function ReconciliationRow({ entry }: { entry: ReconciliationEntry }) {
  return (
    <tr className={entry.status === 'matched' ? 'text-slate-700' : 'bg-amber-50/40 text-slate-800'}>
      <td className="whitespace-nowrap px-3 py-2 font-medium">{statusLabel(entry.status)}</td>
      <td className="whitespace-nowrap px-3 py-2 font-mono text-xs">
        {entry.invoice_number ?? '—'}
      </td>
      <td className="whitespace-nowrap px-3 py-2">
        {entry.property_reference ?? 'Needs mapping'}
      </td>
      <td className="whitespace-nowrap px-3 py-2">{entry.vendor_name ?? '—'}</td>
      <td className="whitespace-nowrap px-3 py-2 text-right">
        {entry.statement_amount === null ? '—' : formatCurrency(entry.statement_amount)}
      </td>
      <td className="whitespace-nowrap px-3 py-2 text-right">
        {entry.invoice_amount === null ? '—' : formatCurrency(entry.invoice_amount)}
      </td>
      <td className="whitespace-nowrap px-3 py-2 text-right">
        {entry.difference === null ? '—' : formatCurrency(entry.difference)}
      </td>
    </tr>
  );
}

function statusLabel(status: ReconciliationEntry['status']): string {
  const labels: Record<ReconciliationEntry['status'], string> = {
    matched: 'Matched',
    missing_invoice: 'Missing invoice',
    amount_mismatch: 'Amount mismatch',
    unlisted_invoice: 'Not on statement',
    duplicate_invoice: 'Duplicate invoice',
  };
  return labels[status];
}
