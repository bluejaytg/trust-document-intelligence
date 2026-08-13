import { useParams, Link } from 'react-router-dom';
import { ArrowLeft, ScrollText, Hash } from 'lucide-react';
import { useAuditTrail } from '@/hooks/queries';
import { formatDateTime } from '@/lib/presentation';
import { Spinner } from '@/components/common/Spinner';
import { ErrorBanner } from '@/components/common/ErrorBanner';
import { EmptyState } from '@/components/common/EmptyState';
import { Badge } from '@/components/common/Badge';

export function AuditPage() {
  const { batchId } = useParams<{ batchId: string }>();
  const auditQuery = useAuditTrail(batchId);

  if (auditQuery.isLoading) {
    return (
      <div className="flex items-center justify-center py-12">
        <Spinner className="h-6 w-6 text-slate-400" />
      </div>
    );
  }

  if (auditQuery.isError) {
    return (
      <div className="space-y-4">
        <Link to={batchId ? `/batches/${batchId}` : '/'} className="inline-flex items-center gap-1 text-sm text-slate-500 hover:text-slate-700">
          <ArrowLeft className="h-4 w-4" />
          Back to Batch
        </Link>
        <ErrorBanner message="Failed to load audit trail." />
      </div>
    );
  }

  const events = auditQuery.data ?? [];

  return (
    <div className="space-y-6">
      <div>
        <Link
          to={batchId ? `/batches/${batchId}` : '/'}
          className="inline-flex items-center gap-1 text-sm text-slate-500 hover:text-slate-700"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Batch
        </Link>
        <div className="mt-3 flex items-center gap-3">
          <h1 className="text-xl font-bold text-slate-900">Audit Trail</h1>
          <span className="text-sm text-slate-500">{events.length} events</span>
        </div>
        <p className="mt-1 text-sm text-slate-600">
          Operational event timeline for this batch. Events are hash-chained for integrity.
        </p>
      </div>

      {events.length === 0 ? (
        <EmptyState
          icon={<ScrollText className="h-10 w-10" />}
          title="No audit events"
          description="No events have been recorded for this batch yet."
        />
      ) : (
        <div className="rounded-lg border border-slate-200 bg-white shadow-sm">
          <div className="space-y-0">
            {events.map((event, index) => (
              <div
                key={event.event_id}
                className="flex gap-4 border-b border-slate-100 px-5 py-4 last:border-b-0"
              >
                <div className="flex flex-col items-center">
                  <div className="flex h-8 w-8 items-center justify-center rounded-full bg-slate-100">
                    <span className="text-xs font-medium text-slate-600">
                      {index + 1}
                    </span>
                  </div>
                  {index < events.length - 1 && (
                    <div className="mt-1 w-px flex-1 bg-slate-200" />
                  )}
                </div>
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2">
                    <Badge variant="info">{event.event_type}</Badge>
                    <span className="text-xs text-slate-500">
                      {formatDateTime(event.occurred_at)}
                    </span>
                  </div>
                  <p className="mt-1 text-xs text-slate-600">
                    Actor: <span className="font-medium text-slate-700">{event.actor_subject}</span>
                    {event.document_id && (
                      <>
                        {' '}· Document: <span className="font-mono text-slate-500">{event.document_id.slice(0, 8)}…</span>
                      </>
                    )}
                  </p>
                  {Object.keys(event.metadata).length > 0 && (
                    <div className="mt-1.5 flex flex-wrap gap-1.5">
                      {Object.entries(event.metadata).map(([key, value]) => (
                        <span
                          key={key}
                          className="inline-flex items-center rounded bg-slate-50 px-1.5 py-0.5 text-[10px] text-slate-600"
                        >
                          {key}: {value === null ? 'null' : String(value)}
                        </span>
                      ))}
                    </div>
                  )}
                  <div className="mt-1.5 flex items-center gap-1 text-[10px] text-slate-400">
                    <Hash className="h-3 w-3" />
                    <span className="font-mono">{event.event_hash.slice(0, 16)}…</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
