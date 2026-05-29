import { describe, it, expect } from 'vitest';
import { resolveLabel, identityTranslator } from '@dibaso/ui-renderer';

describe('resolveLabel (key-first label resolution)', () => {
  it('returns the translated value when the translator knows the key', () => {
    const t = (k: string) => (k === 'customer.entity.title' ? 'Customer' : k);
    expect(resolveLabel(t, 'customer.entity.title', 'Customer (literal)')).toBe('Customer');
  });

  it('falls back to the literal when the translator echoes the key', () => {
    expect(resolveLabel(identityTranslator, 'card.tab.main.title', 'Main')).toBe('Main');
  });

  it('falls back to the literal when no key is provided', () => {
    expect(resolveLabel(identityTranslator, undefined, 'Overview')).toBe('Overview');
  });

  it('uses the key as a last resort when no fallback exists', () => {
    expect(resolveLabel(identityTranslator, 'card.section.details.title', undefined)).toBe(
      'card.section.details.title',
    );
  });

  it('returns empty string when neither key nor fallback exist', () => {
    expect(resolveLabel(identityTranslator, undefined, undefined)).toBe('');
  });
});
