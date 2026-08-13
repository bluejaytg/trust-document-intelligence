import type { ReconciliationSummary } from '@/api/types';

export function ReconciliationPanel({ summary }: { summary: ReconciliationSummary }) {
  return (
    <section className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
      <h2 className="text-base font-semibold text-slate-900">Vendor Reconciliation</h2>
      <p className="mt-1 text-sm text-slate-500">
        {summary.matched} matched records across {summary.statement_transactions} statement lines.
      </p>
    </section>
  );
}
