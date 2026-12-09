// Health of optional external services from core-api /diagnostics/services, read by ServiceAvailabilityBanner; a failed fetch leaves it empty, so only real probe results drive the banner.
import { writable } from 'svelte/store';
import { apiGet } from '#lib/api/client.ts';

type ServiceStatus = { enabled: boolean; healthy: boolean };

export const serviceAvailability = writable<Record<string, ServiceStatus>>({});

export async function fetchServiceAvailability(): Promise<void> {
  serviceAvailability.set(await apiGet('/diagnostics/services').then((d) => d?.services ?? {}, () => ({})));
}
