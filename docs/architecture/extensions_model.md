# Extension Model (Business Central-inspired, Deterministic in dibaso)

`dibaso-core` adopts the same **non-overwriting extension philosophy**:

- add fields via extension patches, not base table rewrites
- add UI elements via view/form patches, not hard-coded page forks
- attach behavior via event/tool/workflow subscriptions, not base-app edits
- declare dependencies explicitly between extension packages

## dibaso rules

1. **Extensions concur; they do not overwrite each other** by default.
2. **Hard conflicts are detected** before preview or promotion:
   - same logical field with incompatible type/storage
   - same UI control key on the same form section
   - same MCP tool field patched with incompatible schema
3. **Soft collisions are ordered deterministically**:
   - dependency graph (topological order)
   - explicit `before` / `after` rules
   - optional user overrides
   - stable tie-breaker (priority, extension_id)
4. **The user can override order** when several extensions target the same UI anchor.
5. **Preview comes before promotion**: all metadata patches, SQL migrations, MCP diffs, and generated tests are shown in a review artifact.

## Recommended execution phases

1. Schema patches (fields / constraints)
2. Security patches (visibility / ACL)
3. UI patches
4. Tool / API schema patches
5. Generated tests
6. Preview deploy + automated test run
7. Human approval
8. Promotion

## Public example

See `examples/customer_notes_extension/` and the endpoints:
- `GET /v1/examples/extensions/customer-notes/spec`
- `POST /v1/examples/extensions/customer-notes/from-prompt`


## Multiple concurrent examples

See the public examples:
- `examples/customer_notes_extension/`
- `examples/customer_linkedin_extension/`

These demonstrate that two independent extensions can target the same logical entity (`customer`)
without overwriting each other:
- `notes` targets the `delivery_logistics` section
- `linkedin_profile_url` targets the `contact_information` section

A combined preview is exposed at:
- `GET /v1/examples/extensions/customer-bundle/spec`


## Aggregate/submodel extensions

Not all extensions are simple field patches. Some, such as `party-bank-accounts`, introduce a new aggregate with additive tables, UI tabs, tool schemas, and validation/security policies. These extensions still concur with field extensions, but they are treated as higher-risk and usually require HITL review even when the SQL is additive.

## Extension lifecycle events and collaboration anchors

Extension lifecycle transitions (activation, deactivation, snapshot, review) are candidates for event envelope emission using the shared `EventEnvelope` from `dibaso_common.eventing` (see 008).

### Resource URN anchoring

Activation and review artifacts can be referenced by `resource_urn` in the collaboration model (006):

| Artifact | URN pattern | Example |
|----------|------------|--------|
| Extension activation | `urn:dibaso:ext:activation:{activation_id}` | `urn:dibaso:ext:activation:a1b2c3` |
| Extension snapshot | `urn:dibaso:ext:snapshot:{snapshot_id}` | `urn:dibaso:ext:snapshot:d4e5f6` |
| Extension review | `urn:dibaso:ext:review:{review_id}` | `urn:dibaso:ext:review:g7h8i9` |

This allows threads, comments, and annotations from the collaboration framework to attach to extension review artifacts, enabling structured review workflows with discussion.

**Note:** This section documents the planned convention.  Code integration will occur during 006 implementation (COLLAB-003 `events.py` and COLLAB-004 API routes).
