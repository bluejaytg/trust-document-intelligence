import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard, FilePlus2, FolderOpen, ClipboardCheck, ScrollText,
  ShieldCheck, CalendarDays, ClipboardList, Users, House, Wrench, PhoneCall,
} from 'lucide-react';
import { cn } from '@/lib/utils';

const documentItems = [
  { to: '/', label: 'Document Overview', icon: LayoutDashboard, end: true },
  { to: '/batches/new', label: 'New Batch', icon: FilePlus2 },
  { to: '/batch', label: 'Current Batch', icon: FolderOpen },
  { to: '/review', label: 'Review Queue', icon: ClipboardCheck },
  { to: '/audit', label: 'Audit Trail', icon: ScrollText },
];
const operationsItems = [
  { to: '/operations', label: 'Owner Command Center', icon: LayoutDashboard, end: true },
  { to: '/operations/briefing', label: 'Morning Crew (9)', icon: PhoneCall },
  { to: '/operations/dispatch', label: 'Daily Dispatch', icon: CalendarDays },
  { to: '/operations/maintenance', label: 'Maintenance Intake', icon: ClipboardList },
  { to: '/operations/workers', label: 'Workers & Skills', icon: Users },
  { to: '/operations/move-ins', label: 'Move-in Readiness', icon: House },
];

interface SidebarProps {
  open: boolean;
  onClose: () => void;
}

export function Sidebar({ open, onClose }: SidebarProps) {
  const menu = (items: typeof documentItems) => items.map(item => {
    const Icon = item.icon;
    return <NavLink
      key={item.to} to={item.to} end={item.end} onClick={onClose}
      className={({ isActive }) => cn(
        'flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium transition-colors',
        isActive ? 'bg-slate-900 text-white' : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
      )}>
      <Icon className="h-4 w-4 shrink-0" />{item.label}
    </NavLink>;
  });

  return <>
    {open && <div className="fixed inset-0 z-30 bg-slate-900/20 lg:hidden" onClick={onClose} />}
    <aside className={cn(
      'fixed left-0 top-0 z-40 h-full w-64 border-r border-slate-200 bg-white transition-transform lg:static lg:translate-x-0',
      open ? 'translate-x-0' : '-translate-x-full'
    )}>
      <div className="flex h-14 items-center gap-2 border-b border-slate-200 px-5">
        <div className="flex h-8 w-8 items-center justify-center rounded-md bg-slate-900 text-white">
          <ShieldCheck className="h-5 w-5" />
        </div>
        <div className="leading-tight">
          <p className="text-sm font-bold text-slate-900">T.R.U.S.T.</p>
          <p className="text-[10px] text-slate-500">Property Operations</p>
        </div>
      </div>
      <div className="h-[calc(100%-112px)] overflow-y-auto px-3 py-4">
        <p className="mb-2 px-3 text-[11px] font-bold uppercase tracking-widest text-slate-400">Operations demo</p>
        <nav aria-label="Operations" className="space-y-1">{menu(operationsItems)}</nav>
        <p className="mb-2 mt-6 px-3 text-[11px] font-bold uppercase tracking-widest text-slate-400">Document intelligence</p>
        <nav aria-label="Documents" className="space-y-1">{menu(documentItems)}</nav>
        <div className="mt-6 flex items-center gap-2 rounded-lg bg-amber-50 px-3 py-2 text-xs font-semibold text-amber-800">
          <Wrench className="h-4 w-4" />Operations screens use fictional demo data
        </div>
      </div>
      <div className="absolute bottom-0 left-0 right-0 border-t border-slate-200 bg-white px-5 py-3">
        <p className="text-[10px] text-slate-400">Powered by Bluejay Technology Group</p>
      </div>
    </aside>
  </>;
}
