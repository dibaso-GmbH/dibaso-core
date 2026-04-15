import { writable } from 'svelte/store';
import type { SessionInfo } from '$lib/api/auth';

export const sessionStore = writable<SessionInfo>({ authenticated: false, user: null });
