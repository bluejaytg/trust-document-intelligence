import { cn } from '@/lib/utils';

interface StatusChipProps {
  label: string;
  className?: string;
}

export function StatusChip({ label, className }: StatusChipProps) {
  return (
    <span
      className={cn(
        'inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium whitespace-nowrap',
        className
      )}
    >
      {label}
    </span>
  );
}
