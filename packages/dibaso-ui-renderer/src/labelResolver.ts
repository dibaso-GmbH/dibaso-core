/**
 * Key-first label resolution for the UI renderer.
 *
 * Schemas carry both a localisation key (e.g. `labelKey`, `titleKey`,
 * `headerKey`) and a literal fallback (`label`, `title`, `headerName`).
 * The renderer is framework-agnostic and receives an optional translator
 * `t`. When a key is present it is resolved through `t`; the literal value
 * is used as the fallback when no key exists or the translator returns the
 * key unchanged (i.e. no translation registered).
 */

export type Translator = (key: string) => string;

/** Identity translator used when no i18n runtime is provided. */
export const identityTranslator: Translator = (key) => key;

/**
 * Resolve a key-first label.
 *
 * @param t        translator function (defaults to identity)
 * @param key      optional localisation key
 * @param fallback optional literal fallback
 */
export function resolveLabel(
  t: Translator,
  key: string | undefined | null,
  fallback: string | undefined | null,
): string {
  if (key) {
    const resolved = t(key);
    // A translator that does not know the key conventionally echoes it back.
    if (resolved && resolved !== key) {
      return resolved;
    }
  }
  return fallback ?? key ?? '';
}
