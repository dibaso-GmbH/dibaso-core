// Plan 120 P10 — minimal $app/navigation stub for vitest.
// SvelteKit doesn't run in our test config; the only consumer in tests
// is DirtyStateGuard.svelte which imports `beforeNavigate`.
export function beforeNavigate(_cb: (nav: unknown) => void) {
  // no-op in tests
}
export function afterNavigate(_cb: (nav: unknown) => void) {
  // no-op
}
export function goto(_url: string) {
  return Promise.resolve();
}
export function invalidateAll() {
  return Promise.resolve();
}
