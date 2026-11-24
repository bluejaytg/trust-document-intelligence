import { describe, expect, it } from 'vitest';
import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { OperationsDemoPage } from '@/pages/OperationsDemoPage';

function startWalkthrough() {
  render(
    <MemoryRouter initialEntries={['/operations']}>
      <Routes>
        <Route path="/operations/*" element={<OperationsDemoPage />} />
      </Routes>
    </MemoryRouter>
  );
  return userEvent.setup();
}

describe('Monday maintenance walkthrough — simulated roles, no real auth', () => {
  it('enters as Owner, shows a quick overview, and keeps dispatch controls out of owner view', async () => {
    const user = startWalkthrough();
    expect(screen.getByRole('heading', { name: "Who's running the day?" })).toBeInTheDocument();
    expect(screen.getByText(/No account or password required/)).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: /Enter as Owner/i }));
    expect(screen.getByRole('heading', { name: 'Owner Command Center' })).toBeInTheDocument();
    expect(screen.getByText("What's happening right now?")).toBeInTheDocument();
    await user.click(screen.getByRole('link', { name: 'Daily dispatch' }));
    expect(screen.getAllByText(/Owner view · Switch to Dispatcher/).length).toBeGreaterThan(0);
    expect(screen.queryByRole('button', { name: 'Record assignment' })).not.toBeInTheDocument();
  });

  it('takes the dispatcher from phone access to verified closeout and catches a surprise leak', async () => {
    const user = startWalkthrough();
    await user.click(screen.getByRole('button', { name: /Enter as Dispatcher/i }));
    expect(screen.getByRole('heading', { name: 'Morning Crew Briefing' })).toBeInTheDocument();
    await user.click(screen.getByRole('link', { name: 'Daily dispatch' }));
    expect(screen.getByRole('heading', { name: 'Daily Dispatch Board' })).toBeInTheDocument();

    let job = within(screen.getByTestId('job-MO-102'));
    expect(job.queryByRole('button', { name: 'Mark in progress' })).not.toBeInTheDocument();
    await user.click(job.getByRole('button', { name: 'Confirm resident access' }));
    job = within(screen.getByTestId('job-MO-102'));
    await user.click(job.getByRole('button', { name: 'Record worker phone confirmation' }));
    job = within(screen.getByTestId('job-MO-102'));
    await user.click(job.getByRole('button', { name: 'Mark in progress' }));
    job = within(screen.getByTestId('job-MO-102'));
    await user.click(job.getByRole('button', { name: 'Worker reported completion' }));
    job = within(screen.getByTestId('job-MO-102'));
    await user.click(job.getByRole('button', { name: 'Office verifies closeout' }));
    expect(screen.queryByTestId('job-MO-102')).not.toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Simulate urgent leak' }));
    const emergency = within(screen.getByTestId('job-MO-EMERGENCY'));
    expect(emergency.getByText(/Urgent human review/)).toBeInTheDocument();
    expect(emergency.queryByRole('button', { name: /Record assignment/ })).not.toBeInTheDocument();
    expect(screen.getByText(/Urgent event loaded/)).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Switch role' }));
    await user.click(screen.getByRole('button', { name: /Enter as Owner/i }));
    expect(screen.getByRole('heading', { name: 'Owner Command Center' })).toBeInTheDocument();
    expect(screen.getByText(/safety triage required/)).toBeInTheDocument();
    expect(screen.getByText(/jobs verified closed/)).toBeInTheDocument();
  });

  it('captures a new office call and suggests a worker for the correct trade', async () => {
    const user = startWalkthrough();
    await user.click(screen.getByRole('button', { name: /Enter as Dispatcher/i }));
    await user.click(screen.getByRole('link', { name: 'Maintenance intake' }));
    await user.type(screen.getByLabelText('Resident or office contact'), 'Fictional Resident D');
    await user.selectOptions(screen.getByLabelText('Issue category'), 'plumbing');
    await user.type(screen.getByLabelText('Available resident access windows'), 'Monday 1 PM–4 PM');
    await user.type(screen.getByLabelText('What did the resident report?'), 'Faucet needs a replacement washer');
    await user.click(screen.getByRole('button', { name: 'Add to queue' }));

    expect(screen.getByText('MO-105 · O2 House')).toBeInTheDocument();
    await user.click(screen.getByRole('link', { name: 'Daily dispatch' }));
    let job = within(screen.getByTestId('job-MO-105'));
    expect(job.getByRole('combobox', { name: 'Recommended worker for MO-105' })).toHaveValue('w-3');
    await user.click(job.getByRole('button', { name: 'Record assignment' }));
    job = within(screen.getByTestId('job-MO-105'));
    expect(job.getByText(/DeShawn/)).toBeInTheDocument();
    expect(job.queryByRole('button', { name: 'Mark in progress' })).not.toBeInTheDocument();
    await user.click(job.getByRole('button', { name: 'Confirm resident access' }));
    job = within(screen.getByTestId('job-MO-105'));
    await user.click(job.getByRole('button', { name: 'Record worker phone confirmation' }));
    job = within(screen.getByTestId('job-MO-105'));
    expect(job.getByRole('button', { name: 'Mark in progress' })).toBeInTheDocument();
  });
});
