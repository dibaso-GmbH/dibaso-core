import { writable, derived } from 'svelte/store';

export interface ServiceStatus {
  enabled: boolean;
  healthy: boolean;
  version: string | null;
  capabilities: string[];
  latency_ms: number | null;
}

export interface ServiceAvailabilityState {
  services: Record<string, ServiceStatus>;
  loaded: boolean;
  error: string | null;
}

const initial: ServiceAvailabilityState = {
  services: {},
  loaded: false,
  error: null,
};

export const serviceAvailability = writable<ServiceAvailabilityState>(initial);

export const isEnterpriseCoreAvailable = derived(
  serviceAvailability,
  ($state) => $state.services['enterprise_core']?.healthy ?? false,
);

export const isEnterpriseCoreEnabled = derived(
  serviceAvailability,
  ($state) => $state.services['enterprise_core']?.enabled ?? true,
);

export async function fetchServiceAvailability(apiBaseUrl: string): Promise<void> {
  try {
    const resp = await fetch(`${apiBaseUrl}/diagnostics/services`);
    if (!resp.ok) {
      serviceAvailability.set({ services: {}, loaded: true, error: `HTTP ${resp.status}` });
      return;
    }
    const data = await resp.json();
    serviceAvailability.set({
      services: data.services ?? {},
      loaded: true,
      error: null,
    });
  } catch (err) {
    serviceAvailability.set({
      services: {},
      loaded: true,
      error: err instanceof Error ? err.message : String(err),
    });
  }
}
