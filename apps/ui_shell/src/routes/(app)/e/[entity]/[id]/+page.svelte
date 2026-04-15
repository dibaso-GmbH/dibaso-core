<script lang="ts">
  import { CardRenderer } from '@dibaso/ui-renderer';
  let { data } = $props();
</script>

<CardRenderer
  entitySchema={data.entitySchema}
  cardViewSchema={data.cardViewSchema}
  record={data.payload.record}
  relations={data.payload.relations}
  roleProfile={data.roleProfile}
  userPrefs={data.userPrefs}
/>
