# dibaso_ui_runtime

Framework-level generic entity UI runtime for the dibaso platform.

This package is the **only** home for the framework-level entity UI
runtime (registry, FastAPI router factory, per-user preferences
service, default card view builder, math-CAPTCHA service, identifier
alias service). It must never be moved into `libs/dibaso_examples`,
which is reserved for example domain plugins.

See [_devel/021_execution_plan.yaml](../../_devel/021_execution_plan.yaml)
for the execution baseline and
[LESSONS_LEARNED.md](../../LESSONS_LEARNED.md) for the design history.

## Status

P0 scaffold only. Real implementations land in P1+.
