// Key-first labels: resolve `labelKey`/`titleKey`/`headerKey` through the host translator, fall back to the literal when the translator echoes the key.

export type Translator = (key: string) => string;

export const identityTranslator: Translator = (key) => key;

export function resolveLabel(t: Translator, key: string | undefined | null, fallback: string | undefined | null): string {
  const resolved = key ? t(key) : '';
  return resolved && resolved !== key ? resolved : (fallback ?? key ?? '');
}
