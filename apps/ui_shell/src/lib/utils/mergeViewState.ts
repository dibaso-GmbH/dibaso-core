import type { RoleProfile, UserViewPreferences } from '@dibaso/ui-contracts';

export function mergeViewState<T extends Record<string, unknown>>(
  defaults: T,
  roleProfile?: RoleProfile | null,
  userPrefs?: UserViewPreferences | null
): T & { roleProfile?: RoleProfile | null; userPrefs?: UserViewPreferences | null } {
  return { ...defaults, roleProfile: roleProfile ?? null, userPrefs: userPrefs ?? null };
}
