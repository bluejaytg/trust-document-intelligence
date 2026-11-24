/** Fictional office phone-briefing notes — not operational work orders or call logs. */
export interface CrewBriefing {
  workerId: string;
  yesterday: string;
  today: string;
  blocker: string;
  called: boolean;
}

export const initialCrewBriefings: CrewBriefing[] = [
  { workerId: 'w-1', yesterday: 'Checked HVAC filter and thermostat', today: 'O2 House · Diagnose AC', blocker: 'Resident access needs confirmation', called: false },
  { workerId: 'w-2', yesterday: 'Prepped walls for paint', today: 'Rental 14 · Paint bedrooms', blocker: '', called: false },
  { workerId: 'w-3', yesterday: 'Replaced bathroom shutoff valve', today: 'Rental 7 · Check kitchen faucet', blocker: 'Confirm replacement part', called: false },
  { workerId: 'w-4', yesterday: 'Completed two drywall patches', today: 'Confirm availability and new assignment', blocker: 'Availability unconfirmed', called: false },
  { workerId: 'w-5', yesterday: 'Patched trim and baseboards', today: 'Rental 14 · Trim and finish paint', blocker: '', called: false },
  { workerId: 'w-6', yesterday: 'Unclogged bathroom drain', today: 'Follow up on drain repairs', blocker: '', called: false },
  { workerId: 'w-7', yesterday: 'Changed entry door hardware', today: 'Move-in · Check locks and keys', blocker: 'Pick up door hardware', called: false },
  { workerId: 'w-8', yesterday: 'Inspected heating unit', today: 'Preventive HVAC checks', blocker: '', called: false },
  { workerId: 'w-9', yesterday: 'Cleared a maintenance punch list', today: 'Grounds and supply pickup', blocker: '', called: false },
];

export const crewStats = (briefings: CrewBriefing[]) => ({
  total: briefings.length,
  called: briefings.filter(item => item.called).length,
  pending: briefings.filter(item => !item.called).length,
  blockers: briefings.filter(item => item.blocker.trim().length > 0).length,
});

export const allCrewReady = (briefings: CrewBriefing[]) =>
  briefings.length > 0 && briefings.every(item => item.called);
