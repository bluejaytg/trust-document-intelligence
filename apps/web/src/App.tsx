import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AppLayout } from '@/components/layout/AppLayout';
import { DashboardPage } from '@/pages/DashboardPage';
import { SampleInvoicePage } from '@/pages/SampleInvoicePage';
import { NewBatchPage } from '@/pages/NewBatchPage';
import { BatchPage } from '@/pages/BatchPage';
import { ReviewPage } from '@/pages/ReviewPage';
import { OperationsDemoPage } from '@/pages/OperationsDemoPage';
import { AuditPage } from '@/pages/AuditPage';
import { getLastBatchId } from '@/lib/storage';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      staleTime: 10000,
      refetchOnWindowFocus: false,
    },
  },
});

function CurrentBatchRedirect() {
  const lastBatchId = getLastBatchId();
  if (lastBatchId) {
    return <Navigate to={`/batches/${lastBatchId}`} replace />;
  }
  return <DashboardPage />;
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route element={<AppLayout />}>
            <Route path="/" element={<DashboardPage />} />
            <Route path="/sample" element={<SampleInvoicePage />} />
            <Route path="/batches/new" element={<NewBatchPage />} />
            <Route path="/batches/:batchId" element={<BatchPage />} />
            <Route path="/batches/:batchId/review" element={<ReviewPage />} />
            <Route path="/batches/:batchId/audit" element={<AuditPage />} />
            <Route path="/batch" element={<CurrentBatchRedirect />} />
            <Route path="/review" element={<ReviewPage />} />
            <Route path="/audit" element={<AuditPage />} />
            <Route path="/operations/*" element={<OperationsDemoPage />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  );
}
