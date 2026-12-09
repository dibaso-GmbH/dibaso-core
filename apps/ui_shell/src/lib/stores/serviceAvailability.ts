// Health of optional external services from core-api /diagnostics/services, read by ServiceAvailabilityBanner.
import { writable } from 'svelte/store';
import { apiGet } from '#lib/api/client.ts';

type ServiceStatus = { enabled: boolean; healthy: boolean };

export const serviceAvailability = writable<{ loaded: boolean; services: Record<string, ServiceStatus> }>({
  loaded: false,
  services: {}
});

export async function fetchServiceAvailability(): Promise<void> {
  const services = await apiGet('/diagnostics/services').then((d) => d?.services ?? {}, () => ({}));
  serviceAvailability.set({ loaded: true, services });
}
