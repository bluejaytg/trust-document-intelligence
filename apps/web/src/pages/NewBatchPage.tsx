import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ShieldCheck, Lock, Eye, Loader2, ArrowLeft } from 'lucide-react';
import { useCreateBatch } from '@/hooks/queries';
import { PRIVACY_MODES, DEFAULT_PRIVACY_MODE } from '@/config';
import type { PrivacyMode } from '@/api/types';
import { formatPrivacyMode } from '@/lib/presentation';
import { Button } from '@/components/common/Button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/common/Card';
import { rememberBatchId } from '@/lib/storage';
import { HttpError } from '@/api/client';
import { ErrorBanner } from '@/components/common/ErrorBanner';
import { cn } from '@/lib/utils';

const privacyDescriptions: Record<PrivacyMode, { icon: typeof ShieldCheck; description: string }> = {
  standard: {
    icon: Eye,
    description: 'Retain operational fields as extracted. No redaction of sensitive identifiers.',
  },
  sanitized: {
    icon: ShieldCheck,
    description: 'Redact configured sensitive resident identifiers before structured extraction.',
  },
  maximum: {
    icon: Lock,
    description: 'Apply sanitized rules plus aggressive resident and address aliasing for maximum privacy.',
  },
};

export function NewBatchPage() {
  const navigate = useNavigate();
  const [selectedMode, setSelectedMode] = useState<PrivacyMode>(DEFAULT_PRIVACY_MODE);
  const [error, setError] = useState<string | null>(null);
  const createBatch = useCreateBatch();

  const handleCreate = async () => {
    setError(null);
    try {
      const batch = await createBatch.mutateAsync({ privacy_mode: selectedMode });
      rememberBatchId(batch.batch_id);
      navigate(`/batches/${batch.batch_id}`);
    } catch (err) {
      if (err instanceof HttpError) {
        setError(err.message);
      } else {
        setError('Failed to create batch. Please check your connection and try again.');
      }
    }
  };

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div>
        <button
          onClick={() => navigate(-1)}
          className="mb-3 inline-flex items-center gap-1 text-sm text-slate-500 hover:text-slate-700"
        >
          <ArrowLeft className="h-4 w-4" />
          Back
        </button>
        <h1 className="text-2xl font-bold text-slate-900">New Processing Batch</h1>
        <p className="mt-1 text-sm text-slate-600">
          Choose a privacy mode for this batch. This setting controls how sensitive
          information is handled during processing.
        </p>
      </div>

      {error && <ErrorBanner message={error} />}

      <Card>
        <CardHeader>
          <CardTitle>Privacy Mode</CardTitle>
        </CardHeader>
        <CardContent className="space-y-3">
          {PRIVACY_MODES.map((mode) => {
            const desc = privacyDescriptions[mode];
            const Icon = desc.icon;
            const isSelected = selectedMode === mode;
            return (
              <button
                key={mode}
                onClick={() => setSelectedMode(mode)}
                className={cn(
                  'flex w-full items-start gap-3 rounded-lg border p-4 text-left transition-colors',
                  isSelected
                    ? 'border-slate-900 bg-slate-50 ring-1 ring-slate-900'
                    : 'border-slate-200 bg-white hover:border-slate-300'
                )}
              >
                <div
                  className={cn(
                    'flex h-9 w-9 flex-shrink-0 items-center justify-center rounded-md',
                    isSelected ? 'bg-slate-900 text-white' : 'bg-slate-100 text-slate-500'
                  )}
                >
                  <Icon className="h-5 w-5" />
                </div>
                <div className="flex-1">
                  <p className="text-sm font-semibold text-slate-900">
                    {formatPrivacyMode(mode)}
                  </p>
                  <p className="mt-0.5 text-xs text-slate-600">{desc.description}</p>
                </div>
                {isSelected && (
                  <div className="flex h-5 w-5 flex-shrink-0 items-center justify-center rounded-full bg-slate-900 text-white">
                    <svg className="h-3 w-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}>
                      <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
                    </svg>
                  </div>
                )}
              </button>
            );
          })}
        </CardContent>
      </Card>

      <div className="flex justify-end">
        <Button
          size="lg"
          onClick={handleCreate}
          disabled={createBatch.isPending}
        >
          {createBatch.isPending ? (
            <Loader2 className="h-4 w-4 animate-spin" />
          ) : null}
          Create Batch
        </Button>
      </div>
    </div>
  );
}
