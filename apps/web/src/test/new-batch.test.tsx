import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { BrowserRouter } from 'react-router-dom';
import { NewBatchPage } from '@/pages/NewBatchPage';

const mockFetch = vi.fn();

beforeEach(() => {
  vi.stubGlobal('fetch', mockFetch);
  mockFetch.mockReset();
});

function renderWithProviders(ui: React.ReactElement) {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>{ui}</BrowserRouter>
    </QueryClientProvider>
  );
}

describe('NewBatchPage', () => {
  it('renders privacy mode selector with all modes', () => {
    mockFetch.mockResolvedValue({
      ok: true,
      json: () => Promise.resolve({ status: 'ok', service: 'test' }),
    });

    renderWithProviders(<NewBatchPage />);

    expect(screen.getByText('Standard')).toBeInTheDocument();
    expect(screen.getByText('Sanitized')).toBeInTheDocument();
    expect(screen.getByText('Maximum')).toBeInTheDocument();
  });

  it('creates batch and navigates on success', async () => {
    const user = userEvent.setup();

    mockFetch.mockImplementation((url: string) => {
      if (url.includes('/health')) {
        return Promise.resolve({
          ok: true,
          json: () => Promise.resolve({ status: 'ok', service: 'test' }),
        });
      }
      return Promise.resolve({
        ok: true,
        json: () =>
          Promise.resolve({
            batch_id: 'test-batch-id',
            state: 'created',
            privacy_mode: 'sanitized',
            documents_received: 0,
            documents_processed: 0,
            documents_failed: 0,
            duplicates_detected: 0,
            records_requiring_review: 0,
            total_pages: 0,
            created_at: '2024-01-01T00:00:00Z',
          }),
      });
    });

    renderWithProviders(<NewBatchPage />);

    const createButton = screen.getByText('Create Batch');
    await user.click(createButton);

    await waitFor(() => {
      expect(mockFetch).toHaveBeenCalledWith(
        expect.stringContaining('/v1/batches'),
        expect.objectContaining({ method: 'POST' })
      );
    });
  });

  it('shows error on creation failure', async () => {
    const user = userEvent.setup();

    mockFetch.mockImplementation((url: string) => {
      if (url.includes('/health')) {
        return Promise.resolve({
          ok: true,
          json: () => Promise.resolve({ status: 'ok', service: 'test' }),
        });
      }
      return Promise.resolve({
        ok: false,
        status: 500,
        statusText: 'Internal Server Error',
        json: () => Promise.resolve({}),
      });
    });

    renderWithProviders(<NewBatchPage />);

    const createButton = screen.getByText('Create Batch');
    await user.click(createButton);

    await waitFor(() => {
      expect(screen.getByText(/Server error/i)).toBeInTheDocument();
    });
  });
});
