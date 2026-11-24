import { test, expect } from '@playwright/test';

test.use({ viewport: { width: 1440, height: 900 } });

test('owner and dispatcher complete a Monday scenario with an urgent exception', async ({ page }) => {
  await page.goto('http://127.0.0.1:4173/operations');
  await expect(page.getByRole('heading', { name: "Who's running the day?" })).toBeVisible();
  await page.getByRole('button', { name: /Enter as Owner/i }).click();
  await expect(page.getByRole('heading', { name: 'Owner Command Center' })).toBeVisible();
  await expect(page.getByText("What's happening right now?")).toBeVisible();
  await page.screenshot({ path: 'test-results/owner-overview.png', fullPage: true });

  await page.getByRole('button', { name: 'Switch role' }).click();
  await page.getByRole('button', { name: /Enter as Dispatcher/i }).click();
  await page.getByRole('link', { name: 'Daily dispatch', exact: true }).click();

  const job = page.getByTestId('job-MO-102');
  await expect(job.getByRole('button', { name: 'Mark in progress' })).toHaveCount(0);
  await job.getByRole('button', { name: 'Confirm resident access' }).click();
  await job.getByRole('button', { name: 'Record worker phone confirmation' }).click();
  await job.getByRole('button', { name: 'Mark in progress' }).click();
  await job.getByRole('button', { name: 'Worker reported completion' }).click();
  await job.getByRole('button', { name: 'Office verifies closeout' }).click();
  await expect(job).toHaveCount(0);

  await page.getByRole('button', { name: 'Simulate urgent leak' }).click();
  const emergency = page.getByTestId('job-MO-EMERGENCY');
  await expect(emergency.getByText(/Urgent human review/)).toBeVisible();
  await expect(emergency.getByRole('button', { name: 'Record assignment' })).toHaveCount(0);
  await page.screenshot({ path: 'test-results/dispatcher-urgent-event.png', fullPage: true });

  await page.getByRole('button', { name: 'Switch role' }).click();
  await page.getByRole('button', { name: /Enter as Owner/i }).click();
  await expect(page.getByText('MO-EMERGENCY: safety triage required')).toBeVisible();
  await page.screenshot({ path: 'test-results/owner-after-event.png', fullPage: true });
});

test('a phone request enters the queue and gets a qualified-worker suggestion', async ({ page }) => {
  await page.goto('http://127.0.0.1:4173/operations');
  await page.getByRole('button', { name: /Enter as Dispatcher/i }).click();
  await page.getByRole('link', { name: 'Maintenance intake', exact: true }).click();
  await page.getByLabel('Resident or office contact').fill('Fictional Resident D');
  await page.getByLabel('Issue category').selectOption('plumbing');
  await page.getByLabel('Available resident access windows').fill('Monday 1 PM–4 PM');
  await page.getByLabel('What did the resident report?').fill('Faucet needs a replacement washer');
  await page.getByRole('button', { name: 'Add to queue' }).click();
  await expect(page.getByText('MO-105 · O2 House')).toBeVisible();

  await page.getByRole('link', { name: 'Daily dispatch', exact: true }).click();
  const job = page.getByTestId('job-MO-105');
  await expect(job.getByRole('combobox', { name: 'Recommended worker for MO-105' }))
    .toHaveValue('w-3');
  await job.getByRole('button', { name: 'Record assignment' }).click();
  await expect(job.getByText(/DeShawn/)).toBeVisible();
  await expect(job.getByRole('button', { name: 'Mark in progress' })).toHaveCount(0);
  await job.getByRole('button', { name: 'Confirm resident access' }).click();
  await job.getByRole('button', { name: 'Record worker phone confirmation' }).click();
  await expect(job.getByRole('button', { name: 'Mark in progress' })).toBeVisible();
});

test('real 7–9:30 AM crew briefing records calls and updates owner view', async ({ page }) => {
  await page.goto('http://127.0.0.1:4173/operations');
  await page.getByRole('button', { name: /Enter as Dispatcher/i }).click();
  await expect(page.getByText('Nine workers. One briefing.')).toBeVisible();
  await expect(page.getByTestId('crew-progress')).toHaveText('0/9');
  await expect(page.getByRole('list', { name: 'Nine worker call list' }).getByRole('button')).toHaveCount(9);
  await page.screenshot({ path: 'test-results/crew-morning-before.png', fullPage: true });

  await page.getByRole('textbox', { name: 'Yesterday accomplishments' }).fill('Finished HVAC filters and controls');
  await page.getByRole('textbox', { name: 'Today plan' }).fill('O2 House cooling inspection');
  await page.getByRole('textbox', { name: 'Worker blocker' }).fill('Waiting for resident access');
  await page.getByRole('button', { name: /Record call completed/ }).click();
  await expect(page.getByTestId('crew-progress')).toHaveText('1/9');
  await expect(page.getByRole('heading', { name: 'Marcus' })).toBeVisible();
  await page.screenshot({ path: 'test-results/crew-morning-after-first-call.png', fullPage: true });

  await page.getByRole('button', { name: 'Switch role' }).click();
  await page.getByRole('button', { name: /Enter as Owner/i }).click();
  await expect(page.getByText('1 of 9 recorded')).toBeVisible();
  await page.getByRole('link', { name: 'Morning crew', exact: true }).click();
  await expect(page.getByTestId('crew-progress')).toHaveText('1/9');
  await expect(page.getByRole('textbox', { name: 'Today plan' })).toBeDisabled();
  await expect(page.getByRole('textbox', { name: 'Worker blocker' })).toHaveValue('Waiting for resident access');
  await page.screenshot({ path: 'test-results/crew-owner-handoff.png', fullPage: true });
});
