# UI Shell Testing

The UI shell is tested at three layers:

1. **Unit tests**
   - metadata merging
   - route resolution
   - conditional formatting compilation

2. **Component tests**
   - `GridRenderer.svelte`
   - `CardRenderer.svelte`
   - `Omnibar.svelte`

3. **Playwright E2E**
   - shell bootstrap
   - customer list page
   - omnibar interaction
   - approval task route

## Recommended CI split
- Run unit/component tests on every PR
- Run Playwright smoke tests on PRs touching `apps/ui_shell` or `packages/*`
- Run full cross-service UI tests nightly
