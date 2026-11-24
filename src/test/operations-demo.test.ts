import { describe, expect, it } from 'vitest';
import {
  canStart, candidateWorkers, initialOrders, initialWorkers, knownSafetyHold,
  type WorkOrder,
} from '@/lib/operationsDemo';

describe('T.R.U.S.T. demo dispatch guards', () => {
  it('matches only qualified available workers', () => {
    const order = initialOrders.find(item => item.id === 'MO-104')!;
    const suggestions = candidateWorkers(order, initialWorkers, initialOrders);
    expect(suggestions.map(item => item.name)).toEqual(['DeShawn', 'Raymond']);
    expect(suggestions.every(item => item.skills.includes('plumbing'))).toBe(true);
  });

  it('cannot suggest workers for electrical hazards and water emergencies', () => {
    expect(knownSafetyHold('electrical', 'Outlet sparking')).toBe(true);
    expect(knownSafetyHold('plumbing', 'Burst pipe')).toBe(true);
    const held: WorkOrder = { ...initialOrders[0], safetyHold: true };
    expect(candidateWorkers(held, initialWorkers, initialOrders)).toEqual([]);
  });

  it('requires assigned worker, phone confirmation and resident access before work starts', () => {
    const assigned = initialOrders[0];
    expect(canStart(assigned)).toBe(false);
    expect(canStart({ ...assigned, workerContacted: true })).toBe(false);
    expect(canStart({ ...assigned, access: 'confirmed' })).toBe(false);
    expect(canStart({ ...assigned, access: 'confirmed', workerContacted: true })).toBe(true);
    expect(canStart({ ...assigned, safetyHold: true, access: 'confirmed', workerContacted: true })).toBe(false);
  });

  it('does not recommend workers marked unavailable', () => {
    const order = initialOrders[0];
    expect(candidateWorkers(order, initialWorkers.map(w => ({ ...w, available: false })), initialOrders)).toEqual([]);
  });
});
