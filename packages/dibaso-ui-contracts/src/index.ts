import { z } from 'zod';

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
  importance: z.enum(['primary','secondary','extended']).optional()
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
  })).default([])
});
export type EntitySchema = z.infer<typeof EntitySchema>;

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
  conditionalFormatting: z.array(FormattingRule).optional()
});
export type ListColumnSchema = z.infer<typeof ListColumnSchema>;

export const ListViewSchema = z.object({
  entity: z.string(),
  viewKey: z.string(),
  projection: z.string(),
  columns: z.array(ListColumnSchema),
  defaultSort: z.array(z.object({ field: z.string(), dir: z.enum(['asc','desc']) })).default([]),
  quickFilterFields: z.array(z.string()).default([]),
  toolbarActions: z.array(z.object({ key: z.string(), label: z.string() })).default([]),
  roleProfiles: z.array(z.string()).optional()
});
export type ListViewSchema = z.infer<typeof ListViewSchema>;

export const SectionSchema = z.object({
  key: z.string(),
  title: z.string(),
  kind: z.enum(['section','accordion']).default('section'),
  importance: z.enum(['primary','secondary','extended']).default('primary'),
  fields: z.array(z.string()).optional(),
  components: z.array(z.object({
    kind: z.enum(['inline_grid','relation_summary','timeline','audit_trail','document_list']),
    key: z.string(),
    title: z.string().optional(),
    relationKey: z.string().optional()
  })).optional()
});
export type SectionSchema = z.infer<typeof SectionSchema>;

export const TabSchema = z.object({
  key: z.string(),
  title: z.string(),
  sections: z.array(SectionSchema)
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
  intent: z.enum(['navigate_card','navigate_list','quick_filter_current_list','action','chat','search','disambiguate']),
  entity: z.string().optional(),
  targetId: z.string().optional(),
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
