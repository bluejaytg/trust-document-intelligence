import { apiGet } from '@/api/client';
import type { HealthStatus } from '@/api/types';

export async function checkHealth(): Promise<HealthStatus> {
  return apiGet<HealthStatus>('/health');
}
