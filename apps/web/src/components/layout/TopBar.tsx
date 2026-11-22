import { Menu, Wifi, WifiOff } from 'lucide-react';
import { useLocation } from 'react-router-dom';
import { useHealth } from '@/hooks/queries';
import { config } from '@/config';

interface TopBarProps {
  onMenuClick: () => void;
}

export function TopBar({ onMenuClick }: TopBarProps) {
  const { pathname } = useLocation();
  const isOperations = pathname.startsWith('/operations');
  const { data, isError } = useHealth();
  const connected = !isError && data?.status === 'ok';

  return <header className="flex h-14 items-center justify-between gap-3 border-b border-slate-200 bg-white px-4 lg:px-6">
    <div className="flex min-w-0 items-center gap-3">
      <button onClick={onMenuClick} aria-label="Open navigation"
        className="rounded-md p-1.5 text-slate-500 hover:bg-slate-100 lg:hidden"><Menu className="h-5 w-5" /></button>
      <h1 className="truncate text-sm font-semibold text-slate-900">{isOperations ? 'T.R.U.S.T. Operations Command Center' : 'T.R.U.S.T. Document Intelligence'}</h1>
    </div>
    {isOperations ?
      <span className="shrink-0 rounded-full bg-amber-50 px-2 py-1 text-xs font-semibold text-amber-800">Interactive demo</span> :
      <div className="flex items-center gap-3">
        <span className="hidden text-xs font-medium text-slate-500 sm:inline">
          {config.uploadMode === 'aws' ? 'AWS Mode' : 'Local Mode'} · Development
        </span>
        <div className="flex items-center gap-1.5">
          {connected ?
            <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-medium text-emerald-700"><Wifi className="h-3.5 w-3.5" /><span className="hidden sm:inline">Backend Connected</span><span className="sm:hidden">Connected</span></span> :
            <span className="inline-flex items-center gap-1 rounded-full bg-red-50 px-2.5 py-1 text-xs font-medium text-red-700"><WifiOff className="h-3.5 w-3.5" /><span className="hidden sm:inline">Backend Unavailable</span><span className="sm:hidden">Offline</span></span>}
        </div>
      </div>}
  </header>;
}
