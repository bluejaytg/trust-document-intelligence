import { useLocation, Link } from 'react-router-dom';
import { useMemo, useState, type FormEvent, type ReactNode } from 'react';
import {
  Activity, AlertTriangle, ArrowRight, CalendarClock, CheckCircle2, ClipboardList,
  Clock3, FileText, HardHat, House, Maximize2, Minimize2, PhoneCall,
  Plus, RefreshCw, ShieldAlert, Truck, Users, Wrench,
} from 'lucide-react';
import {
  candidateWorkers, canStart, categoryLabels, countOutstanding, initialMoveIns,
  initialOrders, initialWorkers, knownSafetyHold, phaseLabels, stateLabels,
  type AccessState, type JobState, type MoveIn, type Phase, type Priority,
  type WorkCategory, type WorkOrder, type Worker,
} from '@/lib/operationsDemo';

type View = 'overview' | 'dispatch' | 'maintenance' | 'workers' | 'move-ins';
type Intake = { property: string; resident: string; phone: string; issue: string; category: WorkCategory; priority: Priority; windows: string };
const emptyIntake: Intake = {
  property: 'O2 House', resident: '', phone: '', issue: '', category: 'hvac',
  priority: 'routine', windows: '',
};
const nav: { path: string; view: View; label: string }[] = [
  { path: '/operations', view: 'overview', label: 'Owner overview' },
  { path: '/operations/dispatch', view: 'dispatch', label: 'Daily dispatch' },
  { path: '/operations/maintenance', view: 'maintenance', label: 'Maintenance intake' },
  { path: '/operations/workers', view: 'workers', label: 'Workers & skills' },
  { path: '/operations/move-ins', view: 'move-ins', label: 'Move-in readiness' },
];
const tagStyle = (value: string) => {
  if (['urgent', 'unavailable', 'blocked', 'Needs assignment'].includes(value)) return 'bg-rose-100 text-rose-800';
  if (['confirmed', 'ready', 'Closed', 'In progress'].includes(value)) return 'bg-emerald-100 text-emerald-800';
  if (['high', 'pending', 'Verify completion'].includes(value)) return 'bg-amber-100 text-amber-800';
  return 'bg-slate-100 text-slate-700';
};
function Tag({ children, tone }: { children: ReactNode; tone?: string }) {
  return <span className={'inline-flex rounded-full px-2.5 py-1 text-xs font-semibold ' + tagStyle(tone || String(children))}>{children}</span>;
}
function Panel({ title, subtitle, children, className = '' }: { title: string; subtitle?: string; children: ReactNode; className?: string }) {
  return <section className={'rounded-xl border border-slate-200 bg-white shadow-sm ' + className}>
    <div className="border-b border-slate-100 px-5 py-4">
      <h2 className="font-semibold text-slate-900">{title}</h2>
      {subtitle && <p className="mt-1 text-sm text-slate-500">{subtitle}</p>}
    </div>
    <div className="p-5">{children}</div>
  </section>;
}
function SmallButton({ children, onClick, disabled, primary = false }: { children: ReactNode; onClick: () => void; disabled?: boolean; primary?: boolean }) {
  return <button type="button" onClick={onClick} disabled={disabled}
    className={'rounded-lg px-3 py-2 text-sm font-semibold transition-colors disabled:cursor-not-allowed disabled:opacity-40 ' +
      (primary ? 'bg-slate-900 text-white hover:bg-slate-700' : 'border border-slate-300 bg-white text-slate-700 hover:bg-slate-50')}>
    {children}
  </button>;
}
function Metric({ label, value, accent }: { label: string; value: string | number; accent?: boolean }) {
  return <div className={'rounded-xl border p-4 ' + (accent ? 'border-amber-400/40 bg-amber-400/10' : 'border-white/15 bg-white/10')}>
    <p className="text-xs font-medium uppercase tracking-wide text-slate-300">{label}</p>
    <p className={'mt-2 text-3xl font-bold tabular-nums ' + (accent ? 'text-amber-300' : 'text-white')}>{value}</p>
  </div>;
}

export function OperationsDemoPage() {
  const { pathname } = useLocation();
  const view: View = nav.find(item => item.path === pathname)?.view || 'overview';
  const [orders, setOrders] = useState<WorkOrder[]>(initialOrders);
  const [workers, setWorkers] = useState<Worker[]>(initialWorkers);
  const [moveIns, setMoveIns] = useState<MoveIn[]>(initialMoveIns);
  const [phase, setPhase] = useState<Phase>('monday');
  const [presentation, setPresentation] = useState(false);
  const [intake, setIntake] = useState<Intake>(emptyIntake);
  const [selected, setSelected] = useState<Record<string, string>>({});
  const [activity, setActivity] = useState<string[]>([
    'Friday backlog imported into the illustrative planning queue',
    'Sunday preparation: HVAC and painting assignments proposed',
    'Monday: office access confirmation is pending for O2 House',
  ]);
  const active = orders.filter(order => order.state !== 'closed');
  const needsAssignment = active.filter(order => order.state === 'unassigned');
  const safety = active.filter(order => order.safetyHold);
  const awaitingAccess = active.filter(order => order.access !== 'confirmed');
  const inProgress = active.filter(order => order.state === 'in_progress');
  const closed = orders.filter(order => order.state === 'closed');
  const changeOrder = (id: string, changes: Partial<WorkOrder>, note: string) => {
    setOrders(current => current.map(order => order.id === id ? { ...order, ...changes } : order));
    setActivity(current => [note, ...current].slice(0, 9));
  };
  const addOrder = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!intake.issue.trim() || !intake.windows.trim() || !intake.resident.trim()) return;
    const id = 'MO-' + String(105 + orders.length);
    const hold = knownSafetyHold(intake.category, intake.issue);
    const newOrder: WorkOrder = {
      id, property: intake.property, resident: intake.resident, phone: intake.phone || 'On file',
      issue: intake.issue, category: intake.category, priority: intake.priority,
      windows: intake.windows, access: 'pending', workerContacted: false,
      state: 'unassigned', safetyHold: hold, materials: 'To be assessed', source: 'Office call',
    };
    setOrders(current => [newOrder, ...current]);
    setActivity(current => [id + ': new phone request entered by office; ' + (hold ? 'human safety triage required' : 'awaiting assignment'), ...current].slice(0, 9));
    setIntake(emptyIntake);
  };
  const assign = (order: WorkOrder) => {
    const candidates = candidateWorkers(order, workers, orders);
    const workerId = selected[order.id] || candidates[0]?.id;
    if (!workerId || !candidates.some(worker => worker.id === workerId)) return;
    const worker = workers.find(item => item.id === workerId);
    changeOrder(order.id, { assignedWorkerId: workerId, workerContacted: false, state: 'assigned' },
      order.id + ': assignment recorded for ' + (worker?.name || 'worker') + ' (phone confirmation required)');
  };
  const reset = () => {
    setOrders(initialOrders); setWorkers(initialWorkers); setMoveIns(initialMoveIns);
    setPhase('monday'); setSelected({}); setIntake(emptyIntake);
    setActivity(['Demo reset — fictional maintenance and worker records restored']);
  };
  const recommendationCount = useMemo(() => active.filter(order => candidateWorkers(order, workers, orders).length > 0).length, [active, workers, orders]);

  return <div className={presentation ? 'fixed inset-0 z-50 overflow-y-auto bg-slate-50 p-5 lg:p-8' : 'mx-auto max-w-[1600px] space-y-5'}>
    <div className="flex flex-wrap items-start justify-between gap-3">
      <div>
        <div className="flex flex-wrap items-center gap-2">
          <p className="text-xs font-bold uppercase tracking-widest text-sky-700">Bluejay · T.R.U.S.T. Operations</p>
          <span className="rounded-full border border-amber-300 bg-amber-50 px-2 py-0.5 text-xs font-bold text-amber-800">FICTIONAL DEMO — NO LIVE DISPATCH</span>
        </div>
        <h1 className="mt-1 text-2xl font-bold tracking-tight text-slate-950 lg:text-3xl">Operations Command Center</h1>
        <p className="mt-1 text-sm text-slate-600">Phone-first maintenance coordination · Staff-operated · Owner-supervised</p>
      </div>
      <div className="flex flex-wrap items-center gap-2">
        <SmallButton onClick={reset}><span className="inline-flex items-center gap-1"><RefreshCw className="h-4 w-4" />Reset scenario</span></SmallButton>
        <SmallButton primary onClick={() => setPresentation(!presentation)}>
          <span className="inline-flex items-center gap-1">{presentation ? <Minimize2 className="h-4 w-4" /> : <Maximize2 className="h-4 w-4" />}{presentation ? 'Exit big screen' : 'Big-screen mode'}</span>
        </SmallButton>
      </div>
    </div>
    <nav aria-label="Operations demo screens" className="flex flex-wrap gap-2">
      {nav.map(item => <Link key={item.path} to={item.path}
        className={'rounded-lg px-3 py-2 text-sm font-semibold ' +
          (view === item.view ? 'bg-sky-900 text-white' : 'border border-slate-200 bg-white text-slate-600 hover:bg-slate-100')}>
        {item.label}
      </Link>)}
    </nav>
    <div className="rounded-xl border border-sky-100 bg-sky-50 px-4 py-3">
      <div className="flex flex-wrap items-center gap-2">
        <CalendarClock className="h-4 w-4 text-sky-800" />
        <strong className="text-sm text-sky-900">Walk through your uncle's weekly rhythm</strong>
        <span className="text-xs text-sky-700">Select a checkpoint; all operational entries remain simulated.</span>
      </div>
      <div className="mt-3 flex flex-wrap gap-2">
        {(Object.keys(phaseLabels) as Phase[]).map(key => <button key={key} onClick={() => setPhase(key)}
          className={'rounded-lg border px-3 py-2 text-sm font-medium ' +
            (phase === key ? 'border-sky-900 bg-sky-900 text-white' : 'border-sky-200 bg-white text-sky-900')}>
          {phaseLabels[key]}
        </button>)}
      </div>
      <p className="mt-2 text-sm text-sky-900">{{
        friday: 'Office collects calls, issue categories, resident access windows and unresolved jobs.',
        sunday: 'Dispatcher reviews workers, skills, materials and Monday assignment suggestions.',
        monday: '7 AM calls are made by phone; office sees assignments and confirms resident access.',
        midday: '11 AM–noon review: new requests, delayed jobs, supply runs and follow-up calls.',
      }[phase]}</p>
    </div>

    {view === 'overview' && <>
      <section className="rounded-2xl bg-slate-950 p-5 text-white shadow-lg lg:p-7">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <div><p className="text-xs uppercase tracking-widest text-sky-300">Owner visibility · Demo</p>
            <h2 className="mt-1 text-xl font-bold lg:text-2xl">Maintenance at a glance</h2></div>
          <span className="inline-flex items-center gap-2 rounded-full border border-white/20 px-3 py-1 text-xs text-slate-200">
            <span className="h-2 w-2 rounded-full bg-amber-400" />Simulated records</span>
        </div>
        <div className="grid grid-cols-2 gap-3 lg:grid-cols-5">
          <Metric label="Open tickets" value={countOutstanding(orders)} />
          <Metric label="In progress" value={inProgress.length} />
          <Metric label="Needs assignment" value={needsAssignment.length} />
          <Metric label="Access pending" value={awaitingAccess.length} />
          <Metric label="Safety review" value={safety.length} accent />
        </div>
        <div className="mt-4 flex flex-wrap gap-4 text-sm text-slate-300">
          <span>{workers.filter(worker => worker.available).length} workers available</span>
          <span>{closed.length} jobs verified closed</span>
          <span>{moveIns.filter(item => item.repairs === 'ready' && item.paperwork === 'ready' && item.inspection === 'ready').length} move-ins ready</span>
        </div>
      </section>
      <div className="grid gap-4 lg:grid-cols-[1.5fr_1fr]">
        <Panel title="Field assignments" subtitle="Shared view for the remote owner and leasing office">
          <div className="space-y-3">
            {active.map(order => <div key={order.id} className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-slate-100 bg-slate-50 p-3">
              <div className="min-w-0"><p className="text-sm font-semibold text-slate-900">{order.property} · {categoryLabels[order.category]}</p>
                <p className="text-xs text-slate-500">{order.id} · {order.assignedWorkerId ? workers.find(worker => worker.id === order.assignedWorkerId)?.name : 'Not assigned'} · Access {order.access}</p></div>
              <Tag tone={order.safetyHold ? 'blocked' : stateLabels[order.state]}>{order.safetyHold ? 'Human safety triage' : stateLabels[order.state]}</Tag>
            </div>)}
          </div>
          <Link className="mt-4 inline-flex items-center gap-2 text-sm font-semibold text-sky-800" to="/operations/dispatch">Open dispatch board <ArrowRight className="h-4 w-4" /></Link>
        </Panel>
        <div className="space-y-4">
          <Panel title="Owner's attention" subtitle="Exceptions, not every routine phone call">
            {safety.length === 0 && needsAssignment.length === 0 && awaitingAccess.length === 0
              ? <p className="text-sm text-emerald-700">No pending operational exceptions in this demo.</p>
              : <div className="space-y-3">
                {safety.map(order => <p key={order.id} className="flex items-start gap-2 text-sm text-rose-800"><ShieldAlert className="mt-0.5 h-4 w-4 shrink-0" />{order.id}: safety triage required</p>)}
                {needsAssignment.filter(item => !item.safetyHold).map(order => <p key={order.id} className="flex items-start gap-2 text-sm text-amber-800"><Clock3 className="mt-0.5 h-4 w-4 shrink-0" />{order.id}: awaiting dispatcher decision</p>)}
                <p className="text-sm text-slate-600">{awaitingAccess.length} request(s) need resident-access confirmation.</p>
              </div>}
          </Panel>
          <Panel title="Activity feed" subtitle="Actions within this browser demo">
            <ul className="space-y-3">{activity.slice(0, 5).map((entry, index) =>
              <li key={index} className="flex gap-2 text-sm text-slate-700"><Activity className="mt-0.5 h-4 w-4 shrink-0 text-sky-700" />{entry}</li>)}</ul>
          </Panel>
        </div>
      </div>
      <div className="grid gap-4 md:grid-cols-2">
        <Panel title="Move-in readiness" subtitle="Work still needed before occupancy">
          <div className="space-y-2">{moveIns.map(item => <div key={item.property} className="flex items-center justify-between rounded-lg bg-slate-50 p-3 text-sm">
            <span className="font-semibold">{item.property}</span><Tag tone={item.repairs === 'ready' && item.paperwork === 'ready' && item.inspection === 'ready' ? 'ready' : 'pending'}>
              {item.repairs === 'ready' && item.paperwork === 'ready' && item.inspection === 'ready' ? 'Ready' : 'Needs follow-up'}</Tag></div>)}</div>
          <Link to="/operations/move-ins" className="mt-4 inline-flex items-center gap-2 text-sm font-semibold text-sky-800">Review move-ins <ArrowRight className="h-4 w-4" /></Link>
        </Panel>
        <Panel title="Document Intelligence" subtitle="Existing live document workflow, kept separate">
          <div className="flex gap-3"><FileText className="h-6 w-6 shrink-0 text-sky-800" />
            <p className="text-sm text-slate-600">After staff verifies job completion, demonstrate the existing invoice/receipt extraction and reconciliation workflow. No automatic payments or approvals.</p></div>
          <Link to="/batches/new" className="mt-4 inline-flex items-center gap-2 text-sm font-semibold text-sky-800">Open existing document upload <ArrowRight className="h-4 w-4" /></Link>
        </Panel>
      </div>
    </>}

    {view === 'maintenance' && <div className="grid gap-4 lg:grid-cols-[1fr_1.1fr]">
      <Panel title="Leasing agent · Phone intake" subtitle="Capture a resident's request without waiting for the owner's callback">
        <form onSubmit={addOrder} className="space-y-4">
          <div className="grid gap-3 sm:grid-cols-2">
            <label className="text-sm font-medium text-slate-700">Property
              <select value={intake.property} onChange={e => setIntake({ ...intake, property: e.target.value })} className="mt-1 w-full rounded-lg border border-slate-300 p-2">
                {['O2 House', 'Rental 14', 'Rental 7'].map(p => <option key={p}>{p}</option>)}
              </select></label>
            <label className="text-sm font-medium text-slate-700">Priority
              <select value={intake.priority} onChange={e => setIntake({ ...intake, priority: e.target.value as Priority })} className="mt-1 w-full rounded-lg border border-slate-300 p-2">
                {['routine', 'high', 'urgent'].map(p => <option key={p} value={p}>{p}</option>)}
              </select></label>
            <label className="text-sm font-medium text-slate-700">Resident or office contact
              <input required value={intake.resident} onChange={e => setIntake({ ...intake, resident: e.target.value })} placeholder="Fictional resident name" className="mt-1 w-full rounded-lg border border-slate-300 p-2" /></label>
            <label className="text-sm font-medium text-slate-700">Phone/reference (optional)
              <input value={intake.phone} onChange={e => setIntake({ ...intake, phone: e.target.value })} placeholder="On file" className="mt-1 w-full rounded-lg border border-slate-300 p-2" /></label>
            <label className="text-sm font-medium text-slate-700">Issue category
              <select value={intake.category} onChange={e => setIntake({ ...intake, category: e.target.value as WorkCategory })} className="mt-1 w-full rounded-lg border border-slate-300 p-2">
                {(Object.keys(categoryLabels) as WorkCategory[]).map(p => <option key={p} value={p}>{categoryLabels[p]}</option>)}
              </select></label>
            <label className="text-sm font-medium text-slate-700">Available resident access windows
              <input required value={intake.windows} onChange={e => setIntake({ ...intake, windows: e.target.value })} placeholder="Mon 9–12; Tue 1–4" className="mt-1 w-full rounded-lg border border-slate-300 p-2" /></label>
          </div>
          <label className="block text-sm font-medium text-slate-700">What did the resident report?
            <textarea required value={intake.issue} onChange={e => setIntake({ ...intake, issue: e.target.value })} rows={3} placeholder="Describe the problem as reported by phone" className="mt-1 w-full rounded-lg border border-slate-300 p-2" /></label>
          <p className="rounded-lg bg-amber-50 p-3 text-xs text-amber-900">Known electrical and other safety-critical indicators are flagged for human triage. This simulation is not an emergency service or a substitute for immediate safety escalation.</p>
          <button type="submit" className="inline-flex w-full items-center justify-center gap-2 rounded-lg bg-sky-900 px-4 py-3 font-semibold text-white hover:bg-sky-800"><Plus className="h-4 w-4" />Add simulated maintenance ticket</button>
        </form>
      </Panel>
      <Panel title="Requests visible to dispatch" subtitle="The owner can review remotely; no paperwork handoff required">
        <div className="space-y-3">
          {orders.map(order => <div key={order.id} className="rounded-lg border border-slate-200 p-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <p className="font-semibold text-slate-900">{order.id} · {order.property}</p>
              <Tag tone={order.safetyHold ? 'blocked' : order.priority}>{order.safetyHold ? 'Safety review' : order.priority}</Tag>
            </div>
            <p className="mt-1 text-sm text-slate-700">{order.issue}</p>
            <p className="mt-1 text-xs text-slate-500">{order.resident} · {order.windows}</p>
            <p className="mt-2 text-xs text-slate-600">Assigned: {workers.find(item => item.id === order.assignedWorkerId)?.name || 'Nobody yet'} · Access: {order.access}</p>
          </div>)}
        </div>
      </Panel>
    </div>}

    {view === 'dispatch' && <div className="space-y-4">
      <div className="grid gap-3 sm:grid-cols-3">
        <div className="rounded-xl border border-slate-200 bg-white p-4"><Users className="h-5 w-5 text-sky-700" /><p className="mt-2 text-2xl font-bold">{workers.filter(w => w.available).length}</p><p className="text-sm text-slate-500">Workers marked available</p></div>
        <div className="rounded-xl border border-slate-200 bg-white p-4"><Wrench className="h-5 w-5 text-sky-700" /><p className="mt-2 text-2xl font-bold">{recommendationCount}</p><p className="text-sm text-slate-500">Jobs with qualified candidate(s)</p></div>
        <div className="rounded-xl border border-slate-200 bg-white p-4"><Truck className="h-5 w-5 text-sky-700" /><p className="mt-2 text-2xl font-bold">Phone-first</p><p className="text-sm text-slate-500">No worker app or GPS required</p></div>
      </div>
      <Panel title="Daily assignment board" subtitle="Recommendations are explainable; the authorized dispatcher records the final assignment">
        <div className="space-y-4">
          {orders.filter(o => o.state !== 'closed').map(order => {
            const eligible = candidateWorkers(order, workers, orders);
            return <div key={order.id} className="rounded-xl border border-slate-200 bg-slate-50 p-4">
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div><p className="font-bold text-slate-900">{order.property} · {categoryLabels[order.category]}</p>
                  <p className="text-sm text-slate-700">{order.issue}</p>
                  <p className="mt-1 text-xs text-slate-500">{order.id} · Resident window: {order.windows}</p></div>
                <div className="flex flex-wrap gap-2"><Tag tone={order.priority}>{order.priority}</Tag><Tag tone={order.safetyHold ? 'blocked' : stateLabels[order.state]}>{order.safetyHold ? 'Human safety triage' : stateLabels[order.state]}</Tag></div>
              </div>
              <div className="mt-3 grid gap-2 text-sm sm:grid-cols-3">
                <span><strong>Worker:</strong> {workers.find(item => item.id === order.assignedWorkerId)?.name || 'Unassigned'}</span>
                <span><strong>Resident access:</strong> {order.access}</span>
                <span><strong>Phone contact:</strong> {order.workerContacted ? 'Confirmed by staff' : 'Not confirmed'}</span>
              </div>
              <p className="mt-2 text-xs text-slate-600"><strong>Materials / store run:</strong> {order.materials}</p>
              {order.safetyHold ? <p className="mt-3 flex gap-2 rounded-lg bg-rose-50 p-3 text-sm text-rose-800"><AlertTriangle className="h-4 w-4 shrink-0" />Potential safety hazard. No demo dispatch permitted. Escalate to a qualified human; use appropriate emergency response procedures.</p> :
                <div className="mt-3 flex flex-wrap items-center gap-2">
                  {order.state === 'unassigned' && <>
                    <select aria-label={'Recommended worker for ' + order.id} value={selected[order.id] || eligible[0]?.id || ''} onChange={e => setSelected({ ...selected, [order.id]: e.target.value })} className="rounded-lg border border-slate-300 bg-white p-2 text-sm" disabled={!eligible.length}>
                      {eligible.length ? eligible.map(worker => <option key={worker.id} value={worker.id}>{worker.name} · {worker.skills.map(s => categoryLabels[s]).join(', ')}</option>) : <option value="">No available qualified worker</option>}
                    </select>
                    <SmallButton onClick={() => assign(order)} disabled={!eligible.length} primary>Record assignment</SmallButton>
                  </>}
                  {order.access !== 'confirmed' && <SmallButton onClick={() => changeOrder(order.id, { access: 'confirmed' }, order.id + ': leasing agent confirmed resident access')}>Confirm resident access</SmallButton>}
                  {order.access === 'confirmed' && order.state !== 'closed' && <SmallButton onClick={() => changeOrder(order.id, { access: 'unavailable' }, order.id + ': resident access unavailable; reschedule required')}>Resident unavailable</SmallButton>}
                  {order.state === 'assigned' && !order.workerContacted && <SmallButton onClick={() => changeOrder(order.id, { workerContacted: true }, order.id + ': office confirmed assignment by phone')}>Record worker phone confirmation</SmallButton>}
                  {canStart(order) && <SmallButton primary onClick={() => changeOrder(order.id, { state: 'in_progress' }, order.id + ': job in progress per phone update')}>Mark in progress</SmallButton>}
                  {order.state === 'in_progress' && <SmallButton onClick={() => changeOrder(order.id, { state: 'awaiting_verification' }, order.id + ': worker reported work complete; office verification pending')}>Worker reported completion</SmallButton>}
                  {order.state === 'awaiting_verification' && <SmallButton primary onClick={() => changeOrder(order.id, { state: 'closed' }, order.id + ': office verified job closure')}>Office verifies closeout</SmallButton>}
                </div>}
              <p className="mt-2 text-xs text-slate-500">Dispatch readiness requires a qualified assignment, confirmed worker phone contact, and verified resident access. Safety holds are never bypassed.</p>
            </div>;
          })}
        </div>
      </Panel>
    </div>}

    {view === 'workers' && <Panel title="Worker directory & deterministic matching" subtitle="Capture your uncle's knowledge: which worker handles which jobs. Availability is explicitly confirmed by staff.">
      <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
        {workers.map(worker => <div key={worker.id} className="rounded-xl border border-slate-200 p-4">
          <div className="flex items-start justify-between gap-2">
            <div><HardHat className="h-6 w-6 text-sky-800" /><p className="mt-2 text-lg font-bold text-slate-900">{worker.name}</p></div>
            <Tag tone={worker.available ? 'confirmed' : 'pending'}>{worker.available ? 'Available' : 'Unconfirmed'}</Tag>
          </div>
          <p className="mt-2 text-sm text-slate-600">{worker.note}</p>
          <p className="mt-1 flex items-center gap-1 text-xs text-slate-500"><PhoneCall className="h-3 w-3" />Phone contact</p>
          <div className="mt-3 flex flex-wrap gap-2">{worker.skills.map(skill => <Tag key={skill}>{categoryLabels[skill]}</Tag>)}</div>
          <p className="mt-3 text-sm text-slate-700">Assigned open jobs: {active.filter(o => o.assignedWorkerId === worker.id).length}</p>
          <div className="mt-3"><SmallButton onClick={() => {
            setWorkers(current => current.map(item => item.id === worker.id ? { ...item, available: !item.available } : item));
            setActivity(current => [worker.name + ': demo availability toggled by office', ...current].slice(0, 9));
          }}>{worker.available ? 'Mark unavailable' : 'Confirm available'}</SmallButton></div>
        </div>)}
      </div>
      <p className="mt-4 rounded-lg bg-sky-50 p-3 text-sm text-sky-900">Matching rule: the worker must have the job skill and be marked available; candidates are ordered by current open workload and then name. Safety holds return no candidates. These are demo-only suggestions, not autonomous dispatch decisions.</p>
    </Panel>}

    {view === 'move-ins' && <div className="grid gap-4 lg:grid-cols-2">
      {moveIns.map(item => <Panel key={item.property} title={item.property} subtitle={'Target: ' + item.target}>
        <div className="space-y-3">
          {(['repairs', 'paperwork', 'inspection'] as const).map(field => <div key={field} className="flex items-center justify-between gap-2 rounded-lg border border-slate-100 bg-slate-50 p-3">
            <span className="text-sm font-semibold capitalize text-slate-800">{field}</span>
            <div className="flex items-center gap-2">
              <Tag tone={item[field]}>{item[field]}</Tag>
              <SmallButton disabled={item[field] === 'ready'} onClick={() => {
                setMoveIns(current => current.map(m => m.property === item.property ? { ...m, [field]: 'ready' } : m));
                setActivity(current => [item.property + ': ' + field + ' marked ready in demo', ...current].slice(0, 9));
              }}>Mark ready</SmallButton>
            </div>
          </div>)}
          <p className="text-sm text-slate-600">{item.repairs === 'ready' && item.paperwork === 'ready' && item.inspection === 'ready' ?
            'All illustrative readiness steps complete. Final occupancy authorization remains a human decision.' :
            'Still awaiting one or more steps. No automatic move-in approval.'}</p>
        </div>
      </Panel>)}
      <Panel title="Why move-ins are linked to maintenance" subtitle="A repair delay can delay unit readiness">
        <div className="flex gap-3 text-sm text-slate-700"><House className="h-6 w-6 shrink-0 text-sky-800" />
          <p>Track required repairs, inspection, and paperwork together, without duplicating AppFolio's authoritative leasing records. Section 8 eligibility and housing decisions remain outside the demo.</p></div>
      </Panel>
    </div>}

    <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-200 bg-white p-4">
      <p className="flex max-w-3xl items-start gap-2 text-xs text-slate-600">
        <ClipboardList className="h-4 w-4 shrink-0 text-slate-500" />
        Demo-only, browser-memory state: no live AppFolio, worker tracking, calls, notifications, backend dispatch, or approvals. Reloading may reset the scenario. Existing Document Intelligence remains separate.
      </p>
      <Link to="/batches/new" className="inline-flex items-center gap-2 text-sm font-semibold text-sky-800"><FileText className="h-4 w-4" />Go to document processing <ArrowRight className="h-4 w-4" /></Link>
    </div>
  </div>;
}
