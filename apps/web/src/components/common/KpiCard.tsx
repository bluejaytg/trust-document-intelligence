import type { ReactNode } from 'react';
import { cn } from '@/lib/utils';

interface KpiCardProps {
  label: string;
  value: ReactNode;
  hint?: string;
  variant?: 'default' | 'warning' | 'danger' | 'success';
}

const variantStyles = {
  default: 'border-slate-200 bg-white',
  warning: 'border-amber-200 bg-amber-50',
  danger: 'border-red-200 bg-red-50',
  success: 'border-emerald-200 bg-emerald-50',
};

const valueVariantStyles = {
  default: 'text-slate-900',
  warning: 'text-amber-700',
  danger: 'text-red-700',
  success: 'text-emerald-700',
};

export function KpiCard({ label, value, hint, variant = 'default' }: KpiCardProps) {
  return (
    <div
      className={cn(
        'rounded-lg border px-4 py-3 shadow-sm',
        variantStyles[variant]
      )}
    >
      <p className="text-xs font-medium uppercase tracking-wide text-slate-500">
        {label}
      </p>
      <p className={cn('mt-1 text-2xl font-semibold tabular-nums', valueVariantStyles[variant])}>
        {value}
      </p>
      {hint && <p className="mt-0.5 text-xs text-slate-500">{hint}</p>}
    </div>
  );
}
