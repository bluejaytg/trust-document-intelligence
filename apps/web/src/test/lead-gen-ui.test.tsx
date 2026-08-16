import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { DashboardPage } from '@/pages/DashboardPage';
import { SampleInvoicePage } from '@/pages/SampleInvoicePage';

function renderWithRouter(ui: React.ReactElement) {
  return render(<BrowserRouter>{ui}</BrowserRouter>);
}

describe('lead-generation UI', () => {
  it('explains the AI and deterministic-control boundary on the dashboard', () => {
    renderWithRouter(<DashboardPage />);

    expect(
      screen.getByText(
        /AI reads the documents\. Deterministic T\.R\.U\.S\.T\. checks decide whether the financial records match\./i
      )
    ).toBeInTheDocument();
    expect(screen.getByText('Test Drive Sample Invoice')).toBeInTheDocument();
    expect(screen.getByText('Try Your Own Document')).toBeInTheDocument();
  });

  it('shows a zero-cost synthetic invoice and deterministic match result', () => {
    renderWithRouter(<SampleInvoicePage />);

    expect(screen.getByText('COASTAL BUILDING SUPPLY')).toBeInTheDocument();
    expect(screen.getAllByText('INV-10482').length).toBeGreaterThan(0);
    expect(screen.getByText('Deterministic T.R.U.S.T. checks')).toBeInTheDocument();
    expect(screen.getByText('No exception required')).toBeInTheDocument();
    expect(screen.getByText('Matched')).toBeInTheDocument();
  });
});
