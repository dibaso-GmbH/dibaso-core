import type { OmnibarResolution } from '@dibaso/ui-contracts';

/** Map an omnibar resolution to a SvelteKit route URL.
 *
 * Mode rules:
 *   - prompts containing "create / new / add" → intent=navigate_create
 *     resolves to `/e/{entity}/new` (always edit-style form, no ?mode).
 *   - prompts containing "edit / change / modify / update" → mode=edit,
 *     appended as `?mode=edit` to list / card routes.
 *   - everything else ("show / list / display / open") → mode=view; the
 *     query string is omitted because view is the default.
 */
export function toRoute(resolution: OmnibarResolution): string | null {
  const mode = resolution.mode ?? 'view';
  const suffix = mode === 'edit' ? '?mode=edit' : '';
  if (resolution.intent === 'navigate_create' && resolution.entity) {
    return `/e/${resolution.entity}/new`;
  }
  if (resolution.intent === 'navigate_card' && resolution.entity && resolution.targetId) {
    return `/e/${resolution.entity}/${resolution.targetId}${suffix}`;
  }
  if (resolution.intent === 'navigate_list' && resolution.entity) {
    return `/e/${resolution.entity}/list${suffix}`;
  }
  return null;
}
