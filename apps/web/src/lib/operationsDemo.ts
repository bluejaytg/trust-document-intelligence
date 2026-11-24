export type WorkCategory = 'hvac' | 'painting' | 'plumbing' | 'general' | 'electrical';
export type Priority = 'routine' | 'high' | 'urgent';
export type AccessState = 'pending' | 'confirmed' | 'unavailable';
export type JobState = 'unassigned' | 'assigned' | 'in_progress' | 'awaiting_verification' | 'closed';
export type Phase = 'planning' | 'calls' | 'afternoon';

export interface Worker {
  id: string;
  name: string;
  skills: WorkCategory[];
  available: boolean;
  contact: 'Phone';
  note: string;
}

export interface WorkOrder {
  id: string;
  property: string;
  unit?: string;
  resident: string;
  phone: string;
  issue: string;
  category: WorkCategory;
  priority: Priority;
  windows: string;
  access: AccessState;
  assignedWorkerId?: string;
  workerContacted: boolean;
  state: JobState;
  safetyHold: boolean;
  materials: string;
  source: 'Office call' | 'Friday backlog';
}

export interface MoveIn {
  property: string;
  target: string;
  repairs: 'ready' | 'pending';
  paperwork: 'ready' | 'pending';
  inspection: 'ready' | 'pending';
}

export const initialWorkers: Worker[] = [
  { id: 'w-1', name: 'Earl', skills: ['hvac'], available: true, contact: 'Phone', note: 'HVAC and heat service' },
  { id: 'w-2', name: 'Marcus', skills: ['painting', 'general'], available: true, contact: 'Phone', note: 'Painting and turn preparation' },
  { id: 'w-3', name: 'DeShawn', skills: ['plumbing', 'general'], available: true, contact: 'Phone', note: 'Plumbing and general repairs' },
  { id: 'w-4', name: 'Troy', skills: ['general', 'painting'], available: false, contact: 'Phone', note: 'Availability requires confirmation' },
  { id: 'w-5', name: 'Calvin', skills: ['painting'], available: true, contact: 'Phone', note: 'Trim and finish painting' },
  { id: 'w-6', name: 'Raymond', skills: ['plumbing'], available: true, contact: 'Phone', note: 'Bathroom and drain repairs' },
  { id: 'w-7', name: 'Darnell', skills: ['general'], available: true, contact: 'Phone', note: 'Doors, locks and move-in punch lists' },
  { id: 'w-8', name: 'Nate', skills: ['hvac'], available: true, contact: 'Phone', note: 'Preventive HVAC maintenance' },
  { id: 'w-9', name: 'Victor', skills: ['general'], available: true, contact: 'Phone', note: 'Grounds, repairs and supply pickups' },
];

export const initialOrders: WorkOrder[] = [
  { id: 'MO-102', property: 'O2 House', resident: 'Resident A', phone: 'On file', issue: 'Air conditioner not cooling', category: 'hvac', priority: 'high', windows: 'Monday 9 AM–12 PM; Tuesday 1–4 PM', access: 'pending', assignedWorkerId: 'w-1', workerContacted: false, state: 'assigned', safetyHold: false, materials: 'Diagnose first; parts if required', source: 'Friday backlog' },
  { id: 'MO-103', property: 'Rental 14', resident: 'Vacant unit', phone: 'Office', issue: 'Paint living room and bedrooms', category: 'painting', priority: 'routine', windows: 'Vacant — office key access', access: 'confirmed', assignedWorkerId: 'w-2', workerContacted: true, state: 'in_progress', safetyHold: false, materials: 'Paint, drop cloths, rollers', source: 'Friday backlog' },
  { id: 'MO-104', property: 'Rental 7', resident: 'Resident B', phone: 'On file', issue: 'Kitchen faucet dripping', category: 'plumbing', priority: 'routine', windows: 'Monday 1–4 PM; Wednesday 9 AM–noon', access: 'pending', assignedWorkerId: undefined, workerContacted: false, state: 'unassigned', safetyHold: false, materials: 'Assess on site', source: 'Friday backlog' },
];

export const initialMoveIns: MoveIn[] = [
  { property: 'Rental 14', target: 'This week', repairs: 'pending', paperwork: 'ready', inspection: 'pending' },
  { property: 'Rental 7', target: 'Next week', repairs: 'ready', paperwork: 'pending', inspection: 'ready' },
];

export const phaseLabels: Record<Phase, string> = {
  planning: '7–8 AM planning', calls: '8–9:30 AM calls', afternoon: 'After calls',
};

export const categoryLabels: Record<WorkCategory, string> = {
  hvac: 'HVAC', painting: 'Painting', plumbing: 'Plumbing', general: 'General repair', electrical: 'Electrical',
};

export const stateLabels: Record<JobState, string> = {
  unassigned: 'Needs assignment', assigned: 'Assigned', in_progress: 'In progress',
  awaiting_verification: 'Verify completion', closed: 'Closed',
};

export const knownSafetyHold = (category: WorkCategory, issue: string): boolean => {
  const text = issue.toLowerCase();
  return category === 'electrical'
    || /gas leak|sparks|smoke|fire|burst pipe|active flood|sewage|carbon monoxide|no heat emergency/.test(text);
};

export function candidateWorkers(order: WorkOrder, workers: Worker[], orders: WorkOrder[]): Worker[] {
  if (order.safetyHold || order.state === 'closed') return [];
  const activeLoad = (id: string) => orders.filter(
    item => item.assignedWorkerId === id && item.id !== order.id && item.state !== 'closed'
  ).length;
  return workers
    .filter(worker => worker.available && worker.skills.includes(order.category))
    .sort((a, b) => activeLoad(a.id) - activeLoad(b.id) || a.name.localeCompare(b.name));
}

export function canStart(order: WorkOrder): boolean {
  return !order.safetyHold && order.access === 'confirmed' && Boolean(order.assignedWorkerId)
    && order.workerContacted && order.state === 'assigned';
}

export function countOutstanding(orders: WorkOrder[]): number {
  return orders.filter(order => order.state !== 'closed').length;
}
