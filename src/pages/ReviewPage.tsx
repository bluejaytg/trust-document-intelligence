import { useParams, Link } from 'react-router-dom';
import { ArrowLeft, CheckCircle2 } from 'lucide-react';
import { useRecords, usePatchRecord } from '@/hooks/queries';
import { ReviewCard } from '@/components/review/ReviewCard';
import { Spinner } from '@/components/common/Spinner';
import { ErrorBanner } from '@/components/common/ErrorBanner';
import { EmptyState } from '@/components/common/EmptyState';
import type { RecordPatch } from '@/api/types';

export function ReviewPage() {
  const { batchId } = useParams<{ batchId: string }>();
  const recordsQuery = useRecords(batchId);
  const patchMutation = usePatchRecord();

  if (recordsQuery.isLoading) {
    return (
      <div className="flex items-center justify-center py-12">
        <Spinner className="h-6 w-6 text-slate-400" />
      </div>
    );
  }

  if (recordsQuery.isError) {
    return (
      <div className="space-y-4">
        <Link to={batchId ? `/batches/${batchId}` : '/'} className="inline-flex items-center gap-1 text-sm text-slate-500 hover:text-slate-700">
          <ArrowLeft className="h-4 w-4" />
          Back to Batch
        </Link>
        <ErrorBanner message="Failed to load records. Please check your connection and try again." />
      </div>
    );
  }

  const records = recordsQuery.data ?? [];

  const reviewRecords = records.filter(
    (r) => r.review.required && !r.review.human_reviewed
  );

  const sortedRecords = [...reviewRecords].sort((a, b) => {
    if (a.risk.hard_stop_candidate && !b.risk.hard_stop_candidate) return -1;
    if (!a.risk.hard_stop_candidate && b.risk.hard_stop_candidate) return 1;
    const aSecurity = a.security.prompt_injection_candidate || a.security.prohibited_safety_language;
    const bSecurity = b.security.prompt_injection_candidate || b.security.prohibited_safety_language;
    if (aSecurity && !bSecurity) return -1;
    if (!aSecurity && bSecurity) return 1;
    return a.confidence.overall - b.confidence.overall;
  });

  const reviewedCount = records.filter((r) => r.review.human_reviewed).length;
  const totalReviewCount = records.filter((r) => r.review.required).length;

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
          <h1 className="text-xl font-bold text-slate-900">Review Queue</h1>
          <span className="text-sm text-slate-500">
            {reviewedCount} of {totalReviewCount} reviewed
          </span>
        </div>
        <p className="mt-1 text-sm text-slate-600">
          Records requiring human review, prioritized by risk and security flags.
        </p>
      </div>

      {sortedRecords.length === 0 ? (
        <EmptyState
          icon={<CheckCircle2 className="h-10 w-10" />}
          title="No records require review"
          description={
            totalReviewCount === 0
              ? 'All records have been reviewed or none require review.'
              : 'All review-required records have been marked as reviewed.'
          }
        />
      ) : (
        <div className="space-y-4">
          {sortedRecords.map((record) => (
            <ReviewCard
              key={record.document_id}
              record={record}
              onSave={(documentId, patch: RecordPatch) =>
                patchMutation.mutate({ documentId, patch })
              }
              onMarkReviewed={(documentId) =>
                patchMutation.mutate({ documentId, patch: { mark_reviewed: true } })
              }
              isSaving={
                patchMutation.isPending &&
                patchMutation.variables?.documentId === record.document_id &&
                !patchMutation.variables?.patch?.mark_reviewed
              }
              isMarkingReviewed={
                patchMutation.isPending &&
                patchMutation.variables?.documentId === record.document_id &&
                patchMutation.variables?.patch?.mark_reviewed === true
              }
            />
          ))}
        </div>
      )}
    </div>
  );
}
