# Offline overlay: replace the built SvelteKit bundle in the prebuilt
# ui-shell image with a locally rebuilt one.
#
# The build sandbox cannot reach the npm/apt registries, so a normal
# multi-stage rebuild fails. The runtime image only serves the static
# `build/` output, so we rebuild that locally (`pnpm --filter
# @dibaso/ui-shell build`) and copy it in. No network required.
#
# Build: docker build -f docker/overlay/ui-shell.overlay.Dockerfile -t dibaso/ui-shell:local .
FROM dibaso/ui-shell:local
COPY apps/ui_shell/build /app/build
