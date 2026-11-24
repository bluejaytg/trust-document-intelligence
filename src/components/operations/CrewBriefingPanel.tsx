import { useState } from 'react';
import { AlertCircle, ArrowRight, Check, CheckCircle2, ClipboardCheck, Phone, RotateCcw, Users } from 'lucide-react';
import { crewStats, type CrewBriefing } from '@/lib/crewBriefingDemo';
import { categoryLabels, type WorkOrder, type Worker } from '@/lib/operationsDemo';

interface Props {
  role: 'owner' | 'dispatcher';
  workers: Worker[];
  orders: WorkOrder[];
  briefings: CrewBriefing[];
  onUpdate: (workerId: string, changes: Partial<CrewBriefing>) => void;
  onCallConfirmation: (workerId: string, called: boolean) => void;
}

export function CrewBriefingPanel({
  role, workers, orders, briefings, onUpdate, onCallConfirmation,
}: Props) {
  const [selectedId, setSelectedId] = useState(workers[0]?.id ?? '');
  const stats = crewStats(briefings);
  const activeId = workers.some(worker => worker.id === selectedId) ? selectedId : workers[0]?.id;
  const worker = workers.find(item => item.id === activeId);
  const note = briefings.find(item => item.workerId === activeId);
  const assigned = orders.filter(item =>
    item.assignedWorkerId === activeId && item.state !== 'closed'
  );
  const canEdit = role === 'dispatcher';
  const nextPending = (excludeId?: string) => {
    const currentIndex = workers.findIndex(item => item.id === activeId);
    const rotated = [...workers.slice(currentIndex + 1), ...workers.slice(0, currentIndex + 1)];
    const next = rotated.find(item =>
      item.id !== excludeId && !briefings.find(note => note.workerId === item.id)?.called
    );
    if (next) setSelectedId(next.id);
  };
  return <div className="space-y-4">
    <section className="rounded-2xl bg-slate-950 p-5 text-white lg:p-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <p className="text-xs font-bold uppercase tracking-widest text-sky-300">8–9:30 AM · Morning phone check-ins</p>
          <h2 className="mt-1 text-xl font-bold">Nine workers. One briefing.</h2>
          <p className="mt-1 text-sm text-slate-300">Yesterday → Today → Blockers → Confirmed</p>
        </div>
        <div className="rounded-xl bg-white/10 px-4 py-2 text-center">
          <p className="text-2xl font-bold tabular-nums" data-testid="crew-progress">{stats.called}/{stats.total}</p>
          <p className="text-xs text-slate-300">Calls recorded</p>
        </div>
      </div>
      <div className="mt-4 h-2 overflow-hidden rounded-full bg-white/20" aria-label="Crew phone check-in progress"
        role="progressbar" aria-valuenow={stats.called} aria-valuemin={0} aria-valuemax={stats.total}>
        <div className="h-full rounded-full bg-sky-400 transition-all" style={{ width: (stats.total ? stats.called / stats.total * 100 : 0) + '%' }} />
      </div>
      <div className="mt-4 flex flex-wrap gap-5 text-sm">
        <span className="flex items-center gap-2"><Users className="h-4 w-4 text-sky-300" />{stats.pending} to contact</span>
        <span className="flex items-center gap-2"><AlertCircle className="h-4 w-4 text-amber-300" />{stats.blockers} blockers noted</span>
        <span className="flex items-center gap-2"><CheckCircle2 className="h-4 w-4 text-emerald-300" />{stats.called} confirmed</span>
      </div>
    </section>

    <div className="grid gap-4 lg:grid-cols-[0.9fr_1.4fr]">
      <section className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
        <div className="mb-3 flex items-center justify-between">
          <h3 className="font-semibold text-slate-900">Call list</h3>
          <span className="text-xs text-slate-500">Select a worker</span>
        </div>
        <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-1" role="list" aria-label="Nine worker call list">
          {workers.map(item => {
            const entry = briefings.find(note => note.workerId === item.id);
            const isActive = item.id === activeId;
            return <button type="button" key={item.id} onClick={() => setSelectedId(item.id)}
              aria-pressed={isActive} data-testid={'crew-worker-' + item.id}
              className={'flex items-center justify-between gap-2 rounded-lg border px-3 py-3 text-left transition ' +
                (isActive ? 'border-sky-600 bg-sky-50' : 'border-slate-200 hover:border-slate-300 hover:bg-slate-50')}>
              <span className="min-w-0">
                <span className="block truncate text-sm font-semibold text-slate-900">{item.name}</span>
                <span className="block truncate text-xs text-slate-500">{item.skills.map(skill => categoryLabels[skill]).join(' · ')}</span>
              </span>
              <span className="flex shrink-0 items-center gap-1">
                {!!entry?.blocker.trim() && <AlertCircle className="h-4 w-4 text-amber-600" aria-label="Blocker recorded" />}
                {entry?.called ? <CheckCircle2 className="h-5 w-5 text-emerald-600" aria-label="Call confirmed" /> :
                  <span className="rounded-full bg-slate-100 px-2 py-1 text-[11px] font-semibold text-slate-600">Pending</span>}
              </span>
            </button>;
          })}
        </div>
      </section>

      <section className="rounded-xl border border-slate-200 bg-white shadow-sm" aria-label="Worker briefing">
        {worker && note && <>
          <header className="flex flex-wrap items-start justify-between gap-3 border-b border-slate-100 p-5">
            <div>
              <p className="text-xs font-bold uppercase tracking-widest text-sky-700">{canEdit ? 'Record phone update' : 'Owner monitoring'}</p>
              <h3 className="mt-1 text-2xl font-bold text-slate-950">{worker.name}</h3>
              <p className="text-xs text-slate-500">{worker.available ? 'Marked available' : 'Availability needs confirmation'} · Phone first</p>
            </div>
            <span className={'rounded-full px-3 py-1 text-xs font-bold ' +
              (note.called ? 'bg-emerald-100 text-emerald-800' : 'bg-amber-100 text-amber-800')}>
              {note.called ? 'Called' : 'Not called yet'}
            </span>
          </header>
          <div className="space-y-4 p-5">
            <div className="grid gap-3">
              <label className="text-sm font-semibold text-slate-800">Yesterday · What got done?
                <textarea aria-label="Yesterday accomplishments" value={note.yesterday} disabled={!canEdit}
                  onChange={event => onUpdate(worker.id, { yesterday: event.target.value })}
                  rows={2} maxLength={240}
                  className="mt-1 block w-full resize-none rounded-lg border border-slate-300 bg-white p-3 text-sm font-normal text-slate-800 disabled:bg-slate-50" />
              </label>
              <label className="text-sm font-semibold text-slate-800">Today · What's the plan?
                <textarea aria-label="Today plan" value={note.today} disabled={!canEdit}
                  onChange={event => onUpdate(worker.id, { today: event.target.value })}
                  rows={2} maxLength={240}
                  className="mt-1 block w-full resize-none rounded-lg border border-slate-300 bg-white p-3 text-sm font-normal text-slate-800 disabled:bg-slate-50" />
              </label>
              <label className="text-sm font-semibold text-slate-800">Blockers · What needs help?
                <input aria-label="Worker blocker" value={note.blocker} disabled={!canEdit}
                  onChange={event => onUpdate(worker.id, { blocker: event.target.value })}
                  placeholder="None" maxLength={180}
                  className="mt-1 block w-full rounded-lg border border-slate-300 bg-white p-3 text-sm font-normal text-slate-800 disabled:bg-slate-50" />
              </label>
            </div>
            {assigned.length > 0 && <div className="rounded-lg bg-sky-50 p-3 text-sm">
              <p className="font-semibold text-sky-900">Assigned maintenance ticket</p>
              {assigned.map(order => <p key={order.id} className="mt-1 text-sky-800">{order.id} · {order.property} · {order.issue}</p>)}
              <p className="mt-2 text-xs text-sky-700">These call notes do not change the official dispatch ticket.</p>
            </div>}
            <div className="flex flex-wrap gap-2">
              {canEdit && <button type="button" disabled={note.called}
                onClick={() => { onCallConfirmation(worker.id, true); nextPending(worker.id); }}
                className="inline-flex items-center gap-2 rounded-lg bg-sky-900 px-4 py-3 text-sm font-bold text-white disabled:opacity-50">
                <Phone className="h-4 w-4" />{note.called ? 'Call recorded' : 'Record call completed'}<Check className="h-4 w-4" />
              </button>}
              {canEdit && note.called && <button type="button" onClick={() => onCallConfirmation(worker.id, false)}
                className="inline-flex items-center gap-2 rounded-lg border border-slate-300 px-4 py-3 text-sm font-semibold text-slate-700">
                <RotateCcw className="h-4 w-4" />Reopen check-in
              </button>}
              <button type="button" onClick={() => nextPending()} disabled={stats.pending === 0}
                className="inline-flex items-center gap-2 rounded-lg border border-slate-300 px-4 py-3 text-sm font-semibold text-slate-700 disabled:opacity-50">
                Next pending <ArrowRight className="h-4 w-4" />
              </button>
            </div>
            {!canEdit && <p className="text-xs text-slate-500"><ClipboardCheck className="mr-1 inline h-4 w-4" />Read-only owner view. Switch to Dispatcher to record calls.</p>}
            {canEdit && <p className="text-xs text-slate-500">Records a reported phone conversation; does not place a call.</p>}
          </div>
        </>}
      </section>
    </div>
  </div>;
}
