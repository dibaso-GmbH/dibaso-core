import { z } from 'zod';

/**
 * Validation rule for FieldSchema.validation.
 * See _devel/010_execution_plan.yaml DR06 for precedence rules.
 * Backend is authoritative. Frontend uses these as UX hints only.
 */
export const FieldValidationRule = z.object({
  kind: z.enum(['regex','minLength','maxLength','min','max','enum']),
  value: z.unknown(),
  errorCode: z.string().optional()
});
export type FieldValidationRule = z.infer<typeof FieldValidationRule>;

export const FieldSchema = z.object({
  key: z.string(),
  label: z.string(),
  type: z.enum([
    'string','text','number','money','date','datetime','boolean','enum','url','email','phone','json','relation'
  ]),
  nullable: z.boolean().default(true),
  editable: z.boolean().default(false),
  visibleByDefault: z.boolean().default(true),
  searchable: z.boolean().default(false),
  sortable: z.boolean().default(false),
  filterable: z.boolean().default(false),
  portalVisibility: z.enum(['internal','customer','vendor','none']).optional(),
  importance: z.enum(['primary','secondary','extended']).optional(),
  // P0 additive (021):
  computedFrom: z.array(z.string()).optional(),
  dependsOn: z.array(z.string()).optional(),
  condition: z.string().optional(),               // CEL; server-evaluated only
  defaultValue: z.unknown().optional(),           // new-record initialisation
  formatHint: z.enum(['plain','email','phone','url','postal','currency','percent']).optional(),
  validation: z.object({ rules: z.array(FieldValidationRule) }).optional(),
  // P0 additive (022 — multilingual labels):
  labelKey: z.string().optional()
});
export type FieldSchema = z.infer<typeof FieldSchema>;

export const EntitySchema = z.object({
  entity: z.string(),
  version: z.string(),
  title: z.string(),
  primaryKey: z.string(),
  fields: z.array(FieldSchema),
  relations: z.array(z.object({
    key: z.string(),
    target: z.string(),
    cardinality: z.enum(['one','many']),
    via: z.string().optional()
  })).default([]),
  // P0 additive (021):
  businessKeyField: z.string().optional(),
  pkRenameEnabled: z.boolean().default(false),
  cardViewKey: z.string().default('default'),
  // P0 additive (022 — delete + cascade + multilingual labels):
  titleKey: z.string().optional(),
  titlePluralKey: z.string().optional(),
  deleteEnabled: z.boolean().default(false),
  deleteMode: z.enum(['hard','soft']).default('hard')
});
export type EntitySchema = z.infer<typeof EntitySchema>;

/**
 * Cascade descriptors for the generic delete preview.
 * See _devel/020_delete_cascade_plan.yaml section 3.
 */
export const CascadeKind = z.enum(['cascade','detach','blocker','history_preserved']);
export type CascadeKind = z.infer<typeof CascadeKind>;

type CascadeNodeOutput = {
  entityKey: string;
  tableName: string;
  labelKey: string;
  kind: CascadeKind;
  rowCount: number;
  children: CascadeNodeOutput[];
  sample?: Record<string, unknown>[];
};

type CascadeNodeInput = Omit<CascadeNodeOutput, 'children'> & {
  children?: CascadeNodeInput[];
};

export const CascadeNode: z.ZodType<CascadeNodeOutput, z.ZodTypeDef, CascadeNodeInput> = z.lazy(() => z.object({
  entityKey: z.string(),
  tableName: z.string(),
  labelKey: z.string(),
  kind: CascadeKind,
  rowCount: z.number().int().nonnegative(),
  children: z.array(CascadeNode).default([]),
  sample: z.array(z.record(z.string(), z.unknown())).max(5).optional()
}));

export const DeletePreview = z.object({
  previewToken: z.string(),
  tokenExpiresAt: z.string(),
  targetSummary: z.object({
    entityKey: z.string(),
    pkValues: z.array(z.string()).min(1),
    titleKey: z.string(),
    recordsResolved: z.array(z.object({
      pk: z.string(),
      label: z.string(),
      etag: z.string()
    }))
  }),
  cascadeRoots: z.array(CascadeNode),
  totalImpact: z.object({
    autoDelete: z.number().int().nonnegative(),
    detach: z.number().int().nonnegative(),
    blockers: z.number().int().nonnegative(),
    historyPreserved: z.number().int().nonnegative()
  }),
  blocked: z.boolean(),
  confirmationPrompt: z.object({
    messageKey: z.string(),
    requiredText: z.string()
  })
});
export type DeletePreview = z.infer<typeof DeletePreview>;

export const FormattingRule = z.object({
  id: z.string(),
  expr: z.string(),
  style: z.record(z.string(), z.string()).optional(),
  styleClass: z.string().optional()
});
export type FormattingRule = z.infer<typeof FormattingRule>;

export const ListColumnSchema = z.object({
  field: z.string(),
  headerName: z.string(),
  width: z.number().optional(),
  pinned: z.enum(['left','right']).optional(),
  formatter: z.string().optional(),
  editable: z.boolean().optional(),
  conditionalFormatting: z.array(FormattingRule).optional(),
  // E4 additive (160 — key-first labels): when present, the UI resolves the
  // header text from the i18n catalog and `headerName` is the fallback.
  headerKey: z.string().optional()
});
export type ListColumnSchema = z.infer<typeof ListColumnSchema>;

export const ListViewSchema = z.object({
  entity: z.string(),
  viewKey: z.string(),
  projection: z.string(),
  columns: z.array(ListColumnSchema),
  defaultSort: z.array(z.object({ field: z.string(), dir: z.enum(['asc','desc']) })).default([]),
  quickFilterFields: z.array(z.string()).default([]),
  toolbarActions: z.array(z.object({ key: z.string(), label: z.string(), labelKey: z.string().optional() })).default([]),
  roleProfiles: z.array(z.string()).optional()
});
export type ListViewSchema = z.infer<typeof ListViewSchema>;

export const ComponentSchema = z.object({
  kind: z.enum(['inline_grid','relation_summary','timeline','audit_trail','document_list']),
  key: z.string(),
  title: z.string().optional(),
  titleKey: z.string().optional(),
  relationKey: z.string().optional()
});
export type ComponentSchema = z.infer<typeof ComponentSchema>;

export const SectionSchema = z.object({
  key: z.string(),
  title: z.string(),
  // E4 additive (160 — key-first labels):
  titleKey: z.string().optional(),
  kind: z.enum(['section','accordion']).default('section'),
  importance: z.enum(['primary','secondary','extended']).default('primary'),
  fields: z.array(z.string()).optional(),
  components: z.array(ComponentSchema).optional()
});
export type SectionSchema = z.infer<typeof SectionSchema>;

export const TabSchema = z.object({
  key: z.string(),
  title: z.string(),
  // E4 additive (160 — key-first labels):
  titleKey: z.string().optional(),
  sections: z.array(SectionSchema).default([]),
  // 162 R1 additive — extension ui_diffs may contribute tab-level components
  // (e.g. inline_grid / relation_summary) without an enclosing section.
  components: z.array(ComponentSchema).optional()
});
export type TabSchema = z.infer<typeof TabSchema>;

export const CardViewSchema = z.object({
  entity: z.string(),
  viewKey: z.string(),
  header: z.object({
    titleField: z.string(),
    subtitleFields: z.array(z.string()).default([])
  }),
  tabs: z.array(TabSchema),
  sidePanels: z.array(z.object({
    key: z.string(),
    title: z.string(),
    kind: z.enum(['evidence','approval','documents','audit'])
  })).optional()
});
export type CardViewSchema = z.infer<typeof CardViewSchema>;

export const RoleProfile = z.object({
  roleKey: z.string(),
  entity: z.string(),
  viewKey: z.string(),
  defaultVisibleColumns: z.array(z.string()),
  defaultPinnedColumns: z.array(z.string()).optional(),
  defaultSort: z.array(z.object({ field: z.string(), dir: z.enum(['asc','desc']) })).optional(),
  defaultExpandedSections: z.array(z.string()).optional(),
  defaultFormatting: z.array(FormattingRule).optional()
});
export type RoleProfile = z.infer<typeof RoleProfile>;

export const UserViewPreferences = z.object({
  principalId: z.string(),
  entity: z.string(),
  viewKey: z.string(),
  hiddenColumns: z.array(z.string()).optional(),
  columnOrder: z.array(z.string()).optional(),
  columnWidths: z.record(z.string(), z.number()).optional(),
  pinnedColumns: z.record(z.string(), z.enum(['left','right']).nullable()).optional(),
  sort: z.array(z.object({ field: z.string(), dir: z.enum(['asc','desc']) })).optional(),
  filters: z.unknown().optional(),
  expandedSections: z.array(z.string()).optional(),
  formattingOverrides: z.array(FormattingRule).optional()
});
export type UserViewPreferences = z.infer<typeof UserViewPreferences>;

export const OmnibarResolution = z.object({
  intent: z.enum(['navigate_card','navigate_list','navigate_create','quick_filter_current_list','action','chat','search','disambiguate']),
  entity: z.string().optional(),
  targetId: z.string().optional(),
  mode: z.enum(['view','edit','create']).optional(),
  confidence: z.number(),
  alternatives: z.array(z.object({
    entity: z.string().optional(),
    targetId: z.string().optional(),
    label: z.string()
  })).default([])
});
export type OmnibarResolution = z.infer<typeof OmnibarResolution>;

export const OmnibarExecuteResponse = z.object({
  mode: z.enum(['navigate','report','chat','hitl','noop']),
  payload: z.unknown().optional()
});
export type OmnibarExecuteResponse = z.infer<typeof OmnibarExecuteResponse>;

export const OmnibarHistoryEntry = z.object({
  log_id: z.string(),
  created_at: z.string(),
  original_query: z.string(),
  refined_query: z.string().nullable().optional(),
  query_parameters: z.unknown().optional(),
  query_response_references: z.unknown().optional()
});
export type OmnibarHistoryEntry = z.infer<typeof OmnibarHistoryEntry>;

export const OmnibarHistoryResponse = z.object({
  rows: z.array(OmnibarHistoryEntry),
  total: z.number(),
  limit: z.number(),
  offset: z.number()
});
export type OmnibarHistoryResponse = z.infer<typeof OmnibarHistoryResponse>;
