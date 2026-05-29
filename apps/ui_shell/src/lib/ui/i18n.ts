// i18n bundle loader (plan 100 P3)
//
// Resolves UI strings against the running message resolver served by
// the API (/v1/ui/labels/{locale}) with a fallback to a tiny built-in
// English+German catalog so component tests can render without a backend.
// Cached per-locale on first fetch.

import { apiGet } from '$lib/api/client';

export type Bundle = Record<string, string>;

const cache = new Map<string, Bundle>();

const FALLBACK_EN: Bundle = {
  'ui.action.cancel': 'Cancel',
  'ui.action.delete_permanently': 'Delete permanently',
  'ui.action.refresh': 'Refresh',
  'ui.action.edit_list': 'Edit list',
  'ui.action.done_editing': 'Done editing',
  'ui.action.new': '+ New',
  'ui.delete.title_one': 'Delete 1 record',
  'ui.delete.title_many': 'Delete {count} records',
  'ui.delete.computing': 'Computing impact…',
  'ui.delete.will_be_deleted': 'Will be deleted',
  'ui.delete.cascade': 'Cascade impact',
  'ui.delete.no_related': 'No related records.',
  'ui.delete.blocked_by_dependents': 'Deletion is blocked by dependent records.',
  'ui.delete.blocked_by_n': 'Deletion is blocked by {n} dependent record(s).',
  'ui.delete.type_to_confirm': 'Type {text} to confirm:',
  'ui.delete.must_type': 'You must type: {text}',
  'ui.list.editing_viewing': 'Editing / Viewing',
  'ui.list.selected': 'selected',
  'ui.list.delete_selected_aria': 'Delete selected records',
  'ui.list.delete': 'Delete',
  'ui.list.title': '{name} — List',
  'ui.component.empty': 'No entries yet.',
  'ui.choose.reset': 'Reset to defaults',
  'ui.choose.column_show': 'Show {label}',
  'ui.choose.column_hide': 'Hide {label}',
  'ui.section.move_up': 'Move {label} up',
  'ui.section.move_down': 'Move {label} down',
  'ui.rename.business_key': 'Business key',
  'ui.rename.primary_key': 'Primary key',
  'ui.rename.new_value': 'New value',
  'ui.rename.commit': 'Rename',
  'ui.rename.alias_recorded': 'Old identifier {old} will continue to resolve.',
  'ui.dirty.discard_prompt': 'Discard unsaved changes?',
};

const FALLBACK_DE: Bundle = {
  'ui.action.cancel': 'Abbrechen',
  'ui.action.delete_permanently': 'Endgültig löschen',
  'ui.action.refresh': 'Aktualisieren',
  'ui.action.edit_list': 'Liste bearbeiten',
  'ui.action.done_editing': 'Bearbeitung beenden',
  'ui.action.new': '+ Neu',
  'ui.delete.title_one': '1 Datensatz löschen',
  'ui.delete.title_many': '{count} Datensätze löschen',
  'ui.delete.computing': 'Auswirkungen werden berechnet…',
  'ui.delete.will_be_deleted': 'Wird gelöscht',
  'ui.delete.cascade': 'Kaskadierungs­auswirkungen',
  'ui.delete.no_related': 'Keine zugehörigen Datensätze.',
  'ui.delete.blocked_by_dependents': 'Löschen ist durch abhängige Datensätze blockiert.',
  'ui.delete.blocked_by_n': 'Löschen ist durch {n} abhängige Datensätze blockiert.',
  'ui.delete.type_to_confirm': 'Tippen Sie {text} zur Bestätigung:',
  'ui.delete.must_type': 'Sie müssen tippen: {text}',
  'ui.list.editing_viewing': 'Bearbeiten / Anzeigen',
  'ui.list.selected': 'ausgewählt',
  'ui.list.delete_selected_aria': 'Ausgewählte Datensätze löschen',
  'ui.list.delete': 'Löschen',
  'ui.list.title': '{name} — Liste',
  'ui.component.empty': 'Noch keine Einträge.',
  'ui.choose.reset': 'Auf Standard zurücksetzen',
  'ui.choose.column_show': '{label} anzeigen',
  'ui.choose.column_hide': '{label} ausblenden',
  'ui.section.move_up': '{label} nach oben verschieben',
  'ui.section.move_down': '{label} nach unten verschieben',
  'ui.rename.business_key': 'Geschäftsschlüssel',
  'ui.rename.primary_key': 'Primärschlüssel',
  'ui.rename.new_value': 'Neuer Wert',
  'ui.rename.commit': 'Umbenennen',
  'ui.rename.alias_recorded': 'Alte Kennung {old} bleibt weiterhin auflösbar.',
  'ui.dirty.discard_prompt': 'Ungespeicherte Änderungen verwerfen?',
};

function fallback(locale: string): Bundle {
  return locale.startsWith('de') ? FALLBACK_DE : FALLBACK_EN;
}

export async function loadBundle(locale: string): Promise<Bundle> {
  const cached = cache.get(locale);
  if (cached) return cached;
  let bundle: Bundle = {};
  try {
    const resp = (await apiGet(`/v1/ui/labels/${locale}`)) as
      | Bundle
      | { locale: string; keys: Bundle };
    if (resp && typeof resp === 'object' && 'keys' in resp) {
      bundle = (resp as { keys: Bundle }).keys ?? {};
    } else {
      bundle = (resp as Bundle) ?? {};
    }
  } catch {
    bundle = {};
  }
  const merged = { ...fallback(locale), ...bundle };
  cache.set(locale, merged);
  return merged;
}

/**
 * Seed the per-locale bundle cache from a server-rendered (SSR) bundle so
 * the client does not re-fetch `/v1/ui/labels/{locale}` on hydration
 * (plan 152 P6). The seeded value is merged over the built-in fallback,
 * mirroring `loadBundle`.
 */
export function seedBundle(locale: string, ssrBundle: Bundle): Bundle {
  const merged = { ...fallback(locale), ...(ssrBundle ?? {}) };
  cache.set(locale, merged);
  return merged;
}

/**
 * Re-fetch the *active-snapshot* bundle, bypassing the per-locale cache, and
 * return the merged bundle plus the active ``snapshotId`` / ``etag`` (plan 165
 * D1/D2). Used by the store's `refresh()` to revalidate after idle.
 */
export async function refreshActiveBundle(
  locale: string
): Promise<{ bundle: Bundle; snapshotId: string | null; etag: string | null }> {
  let raw: Bundle = {};
  let snapshotId: string | null = null;
  let etag: string | null = null;
  try {
    const resp = (await apiGet(`/v1/ui/labels/${locale}?scope=active`)) as {
      keys?: Bundle;
      snapshot_id?: string;
      bundle_etag?: string;
    };
    raw = resp?.keys ?? {};
    snapshotId = resp?.snapshot_id ?? null;
    etag = resp?.bundle_etag ?? null;
  } catch {
    raw = {};
  }
  const merged = { ...fallback(locale), ...raw };
  cache.set(locale, merged);
  return { bundle: merged, snapshotId, etag };
}

export function format(template: string, params: Record<string, unknown>): string {
  return template.replace(/\{(\w+)\}/g, (_, k) =>
    params[k] === undefined ? `{${k}}` : String(params[k])
  );
}

export type T = (key: string, params?: Record<string, unknown>) => string;

export function makeT(bundle: Bundle): T {
  return (key, params = {}) => {
    const tpl = bundle[key] ?? FALLBACK_EN[key] ?? key;
    return format(tpl, params);
  };
}

// Synchronous accessor used by components that have not awaited loadBundle
// yet (renders English defaults until the backend bundle arrives).
export function tSync(locale: string, key: string, params: Record<string, unknown> = {}): string {
  const bundle = cache.get(locale) ?? fallback(locale);
  const tpl = bundle[key] ?? FALLBACK_EN[key] ?? key;
  return format(tpl, params);
}

export const __fallback_en__ = FALLBACK_EN;
export const __fallback_de__ = FALLBACK_DE;
