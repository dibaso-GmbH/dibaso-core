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
    bundle = (await apiGet(`/v1/ui/labels/${locale}`)) as Bundle;
  } catch {
    bundle = {};
  }
  const merged = { ...fallback(locale), ...bundle };
  cache.set(locale, merged);
  return merged;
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
