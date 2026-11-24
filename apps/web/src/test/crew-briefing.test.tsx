import { describe, expect, it } from 'vitest';
import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { OperationsDemoPage } from '@/pages/OperationsDemoPage';
import { crewStats, initialCrewBriefings } from '@/lib/crewBriefingDemo';
import { initialWorkers } from '@/lib/operationsDemo';

function mount() {
  render(<MemoryRouter initialEntries={['/operations']}>
    <Routes><Route path="/operations/*" element={<OperationsDemoPage />} /></Routes>
  </MemoryRouter>);
  return userEvent.setup();
}

describe('Nine-worker morning briefing', () => {
  it('starts with exactly nine fictional workers and unconfirmed calls', () => {
    expect(initialWorkers).toHaveLength(9);
    expect(initialCrewBriefings).toHaveLength(9);
    expect(new Set(initialCrewBriefings.map(x => x.workerId)).size).toBe(9);
    expect(crewStats(initialCrewBriefings)).toEqual({
      total: 9, called: 0, pending: 9, blockers: 4,
    });
  });

  it('dispatcher records outcomes, today plan and blocker, then owner sees them read-only', async () => {
    const user = mount();
    await user.click(screen.getByRole('button', { name: /Enter as Dispatcher/i }));
    expect(screen.getByText('Nine workers. One briefing.')).toBeInTheDocument();
    expect(screen.getByTestId('crew-progress')).toHaveTextContent('0/9');
    const list = screen.getByRole('list', { name: 'Nine worker call list' });
    expect(within(list).getAllByRole('button')).toHaveLength(9);
    expect(screen.getByRole('button', { name: /Record call completed/ })).toBeInTheDocument();

    await user.clear(screen.getByRole('textbox', { name: 'Yesterday accomplishments' }));
    await user.type(screen.getByRole('textbox', { name: 'Yesterday accomplishments' }), 'Cleared the HVAC diagnostic backlog');
    await user.clear(screen.getByRole('textbox', { name: 'Today plan' }));
    await user.type(screen.getByRole('textbox', { name: 'Today plan' }), 'Check O2 House thermostat and coil');
    await user.clear(screen.getByRole('textbox', { name: 'Worker blocker' }));
    await user.type(screen.getByRole('textbox', { name: 'Worker blocker' }), 'Awaiting key access');
    await user.click(screen.getByRole('button', { name: /Record call completed/ }));
    expect(screen.getByTestId('crew-progress')).toHaveTextContent('1/9');
    expect(screen.getByRole('heading', { name: 'Marcus' })).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Switch role' }));
    await user.click(screen.getByRole('button', { name: /Enter as Owner/i }));
    expect(screen.getByText('1 of 9 recorded')).toBeInTheDocument();
    await user.click(screen.getByRole('link', { name: 'Morning crew' }));
    expect(screen.getByTestId('crew-progress')).toHaveTextContent('1/9');
    expect(screen.getByRole('textbox', { name: 'Yesterday accomplishments' })).toHaveValue('Cleared the HVAC diagnostic backlog');
    expect(screen.getByRole('textbox', { name: 'Today plan' })).toHaveValue('Check O2 House thermostat and coil');
    expect(screen.getByRole('textbox', { name: 'Worker blocker' })).toHaveValue('Awaiting key access');
    expect(screen.getByRole('textbox', { name: 'Yesterday accomplishments' })).toBeDisabled();
    expect(screen.queryByRole('button', { name: /Record call completed/ })).not.toBeInTheDocument();
  });

  it('reopen and reset clear the simulated check-in, not the underlying worker roster', async () => {
    const user = mount();
    await user.click(screen.getByRole('button', { name: /Enter as Dispatcher/i }));
    await user.click(screen.getByRole('button', { name: /Record call completed/ }));
    expect(screen.getByTestId('crew-progress')).toHaveTextContent('1/9');
    await user.click(screen.getByTestId('crew-worker-w-1'));
    await user.click(screen.getByRole('button', { name: 'Reopen check-in' }));
    expect(screen.getByTestId('crew-progress')).toHaveTextContent('0/9');
    await user.click(screen.getByRole('button', { name: /Record call completed/ }));
    await user.click(screen.getByRole('button', { name: /Reset scenario/ }));
    expect(screen.getByTestId('crew-progress')).toHaveTextContent('0/9');
    expect(within(screen.getByRole('list', { name: 'Nine worker call list' })).getAllByRole('button')).toHaveLength(9);
  });
});
