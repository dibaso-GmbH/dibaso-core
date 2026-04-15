import type { OmnibarResolution } from '@dibaso/ui-contracts';

export function toRoute(resolution: OmnibarResolution): string | null {
  if (resolution.intent === 'navigate_card' && resolution.entity && resolution.targetId) {
    return `/e/${resolution.entity}/${resolution.targetId}`;
  }
  if (resolution.intent === 'navigate_list' && resolution.entity) {
    return `/e/${resolution.entity}/list`;
  }
  return null;
}
