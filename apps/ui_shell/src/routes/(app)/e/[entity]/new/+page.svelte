<script lang="ts">
  import { goto } from '$app/navigation';
  import { apiPost } from '$lib/api/client';
  import { t } from '$lib/stores/i18n';

  let { data } = $props();

  // Customer create form ── deliberately explicit (the schema only
  // marks a few fields as `editable`; for create we also need the
  // primary key + address).
  let form: Record<string, string> = {
    customer_no: '',
    first_name: '',
    last_name: '',
    delivery_instructions: '',
    street_line: '',
    postal_code: '',
    city: '',
    country_code: ''
  };
  let saving = false;
  let error: string | null = null;

  async function submit(e: Event) {
    e.preventDefault();
    saving = true;
    error = null;
    try {
      const created = await apiPost(`/v1/ui/data/${data.entity}`, form);
      const partyId = created?.record?.party_id;
      if (partyId) {
        await goto(`/e/${data.entity}/${partyId}`, { invalidateAll: true });
      } else {
        await goto(`/e/${data.entity}/list`, { invalidateAll: true });
      }
    } catch (err) {
      error = (err as Error).message ?? $t('entity.error.create_failed');
    } finally {
      saving = false;
    }
  }
</script>

<header class="page-header" data-testid="new-card-header">
  <h1>{$t('entity.mode.new')} {data.entitySchema.titleKey ? $t(data.entitySchema.titleKey) : data.entitySchema.title}</h1>
  <span class="mode-badge" data-testid="mode-badge" data-mode="create">{$t('entity.mode.creating')}</span>
</header>

<form class="edit-card" data-testid="new-form" on:submit={submit}>
  <fieldset>
    <legend>{$t('entity.section.identity')}</legend>
    <label data-testid="field-customer_no">
      <span>{$t('entity.field.customer_no')}</span>
      <input type="text" data-testid="input-customer_no" bind:value={form.customer_no} required />
    </label>
    <label data-testid="field-first_name">
      <span>{$t('entity.field.first_name')}</span>
      <input type="text" data-testid="input-first_name" bind:value={form.first_name} required />
    </label>
    <label data-testid="field-last_name">
      <span>{$t('entity.field.last_name')}</span>
      <input type="text" data-testid="input-last_name" bind:value={form.last_name} required />
    </label>
  </fieldset>
  <fieldset>
    <legend>{$t('entity.section.address')}</legend>
    <label><span>{$t('entity.field.street')}</span><input type="text" data-testid="input-street_line" bind:value={form.street_line} /></label>
    <label><span>{$t('entity.field.postal_code')}</span><input type="text" data-testid="input-postal_code" bind:value={form.postal_code} /></label>
    <label><span>{$t('entity.field.city')}</span><input type="text" data-testid="input-city" bind:value={form.city} /></label>
    <label><span>{$t('entity.field.country')}</span><input type="text" data-testid="input-country_code" bind:value={form.country_code} maxlength="2" /></label>
  </fieldset>
  <fieldset>
    <legend>{$t('entity.section.delivery')}</legend>
    <label><span>{$t('entity.field.delivery_instructions')}</span><textarea rows="2" data-testid="input-delivery_instructions" bind:value={form.delivery_instructions}></textarea></label>
  </fieldset>
  <footer class="actions">
    <button type="submit" data-testid="save-button" disabled={saving}>{saving ? $t('common.action.saving') : $t('entity.action.create_customer')}</button>
    {#if error}<span class="error" data-testid="save-error">{error}</span>{/if}
  </footer>
</form>

<style>
  .page-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 1rem; }
  .mode-badge { font-size: 0.85rem; padding: 0.2rem 0.5rem; border-radius: 0.25rem; background: #dbeafe; color: #1e40af; }
  .edit-card { display: grid; gap: 1rem; max-width: 720px; }
  fieldset { border: 1px solid #e2e8f0; border-radius: 0.375rem; padding: 0.75rem 1rem; display: grid; gap: 0.75rem; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); }
  legend { padding: 0 0.4rem; font-size: 0.95rem; color: #334155; grid-column: 1 / -1; }
  label { display: grid; gap: 0.25rem; }
  input, textarea { padding: 0.4rem 0.5rem; border: 1px solid #cbd5e1; border-radius: 0.25rem; font: inherit; }
  .actions { display: flex; gap: 0.75rem; align-items: center; }
  button { padding: 0.5rem 1rem; border-radius: 0.25rem; border: 1px solid #2563eb; background: #2563eb; color: white; cursor: pointer; }
  button[disabled] { opacity: 0.5; cursor: not-allowed; }
  .error { color: #b91c1c; }
</style>
