<!-- Editable card: renders the card view's fields as inputs and saves only the touched, non-empty values through onSave. -->
<script lang="ts">
  import type { CardViewSchema, EntitySchema, FieldSchema } from '@dibaso/ui-contracts';
  import { resolveLabel, identityTranslator, type Translator } from './labelResolver';

  export let entitySchema: EntitySchema;
  export let cardViewSchema: CardViewSchema;
  export let record: Record<string, unknown>;
  export let onSave: (patch: Record<string, unknown>) => Promise<void> | void;
  export let t: Translator = identityTranslator;

  const fieldMap = new Map(entitySchema.fields.map((f) => [f.key, f]));
  const editableFields: FieldSchema[] = entitySchema.fields.filter((f) => f.editable);
  let dirty: Record<string, unknown> = {};
  let saving = false;
  let error: string | null = null;

  function bind(key: string, value: unknown) {
    dirty[key] = value;
  }

  async function submit() {
    saving = true;
    error = null;
    try {
      const patch = Object.fromEntries(
        Object.entries(dirty).filter(([, v]) => v !== undefined && v !== null && v !== '')
      );
      await onSave(patch);
    } catch (err) {
      error = (err as Error).message ?? t('renderer.editable.save_failed');
    } finally {
      saving = false;
    }
  }
</script>

<form class="edit-card" data-testid="edit-card" on:submit|preventDefault={submit}>
  <header>
    <h1>{record[cardViewSchema.header.titleField] ?? resolveLabel(t, entitySchema.titleKey, entitySchema.title)}</h1>
  </header>

  {#each cardViewSchema.tabs as tab (tab.key)}
    <section class="tab">
      <h2>{resolveLabel(t, tab.titleKey, tab.title)}</h2>
      {#each tab.sections ?? [] as section (section.key)}
        <fieldset>
          <legend>{resolveLabel(t, section.titleKey, section.title)}</legend>
          <div class="fields">
            {#each section.fields ?? [] as key (key)}
              {#if fieldMap.has(key)}
                {@const field = fieldMap.get(key) as FieldSchema}
                <label class="field" data-testid={`field-${key}`}>
                  <span class="label">
                    {resolveLabel(t, field.labelKey, field.label)}{#if !field.editable} <em>{t('renderer.editable.read_only')}</em>{/if}
                  </span>
                  {#if field.editable}
                    {#if field.type === 'text'}
                      <textarea
                        rows="2"
                        data-testid={`input-${key}`}
                        value={(dirty[key] as string) ?? (record[key] as string) ?? ''}
                        on:input={(e) => bind(key, (e.target as HTMLTextAreaElement).value)}
                      ></textarea>
                    {:else if field.type === 'boolean'}
                      <input
                        type="checkbox"
                        data-testid={`input-${key}`}
                        checked={Boolean(dirty[key] ?? record[key])}
                        on:change={(e) => bind(key, (e.target as HTMLInputElement).checked)}
                      />
                    {:else}
                      <input
                        type="text"
                        data-testid={`input-${key}`}
                        value={(dirty[key] as string) ?? (record[key] as string) ?? ''}
                        on:input={(e) => bind(key, (e.target as HTMLInputElement).value)}
                      />
                    {/if}
                  {:else}
                    <span class="value">{record[key] ?? '—'}</span>
                  {/if}
                </label>
              {/if}
            {/each}
          </div>
        </fieldset>
      {/each}
    </section>
  {/each}

  {#if editableFields.length === 0}
    <p class="hint">{t('renderer.editable.no_fields')}</p>
  {/if}

  <footer class="actions">
    <button type="submit" data-testid="save-button" disabled={saving}>
      {saving ? t('renderer.editable.saving') : t('renderer.editable.save')}
    </button>
    {#if error}
      <span class="error" data-testid="save-error">{error}</span>
    {/if}
  </footer>
</form>

<style>
  .edit-card { display: grid; gap: 1rem; }
  fieldset { border: 1px solid #e2e8f0; border-radius: 0.375rem; padding: 0.75rem 1rem; }
  legend { padding: 0 0.4rem; font-size: 0.95rem; color: #334155; }
  .fields { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 0.75rem; }
  .field { display: grid; gap: 0.25rem; }
  .label { font-size: 0.8rem; color: #475467; }
  input[type='text'], textarea { padding: 0.4rem 0.5rem; border: 1px solid #cbd5e1; border-radius: 0.25rem; font: inherit; }
  .actions { display: flex; gap: 0.75rem; align-items: center; }
  button { padding: 0.5rem 1rem; border-radius: 0.25rem; border: 1px solid #2563eb; background: #2563eb; color: white; cursor: pointer; }
  button[disabled] { opacity: 0.5; cursor: not-allowed; }
  .error { color: #b91c1c; }
  .hint { color: #64748b; }
</style>
