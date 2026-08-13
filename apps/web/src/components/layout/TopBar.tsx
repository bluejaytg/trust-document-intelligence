import { Menu, Wifi, WifiOff } from 'lucide-react';
import { useHealth } from '@/hooks/queries';
import { config } from '@/config';

interface TopBarProps {
  onMenuClick: () => void;
}

export function TopBar({ onMenuClick }: TopBarProps) {
  const { data, isError } = useHealth();
  const connected = !isError && data?.status === 'ok';

  return (
    <header className="flex h-14 items-center justify-between border-b border-slate-200 bg-white px-4 lg:px-6">
      <div className="flex items-center gap-3">
        <button
          onClick={onMenuClick}
          className="rounded-md p-1.5 text-slate-500 hover:bg-slate-100 lg:hidden"
        >
          <Menu className="h-5 w-5" />
        </button>
        <div>
          <h1 className="text-sm font-semibold text-slate-900">
            T.R.U.S.T. Document Intelligence
          </h1>
        </div>
      </div>
      <div className="flex items-center gap-3">
        <span className="hidden text-xs font-medium text-slate-500 sm:inline">
          {config.uploadMode === 'aws' ? 'AWS Mode' : 'Local Mode'} · Development
        </span>
        <div className="flex items-center gap-1.5">
          {connected ? (
            <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-medium text-emerald-700">
              <Wifi className="h-3.5 w-3.5" />
              <span className="hidden sm:inline">Backend Connected</span>
              <span className="sm:hidden">Connected</span>
            </span>
          ) : (
            <span className="inline-flex items-center gap-1 rounded-full bg-red-50 px-2.5 py-1 text-xs font-medium text-red-700">
              <WifiOff className="h-3.5 w-3.5" />
              <span className="hidden sm:inline">Backend Unavailable</span>
              <span className="sm:hidden">Offline</span>
            </span>
          )}
        </div>
      </div>
    </header>
  );
}
