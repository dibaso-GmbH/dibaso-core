# See docker/overlay/ui-shell.overlay.Dockerfile for rationale.
# This variant uses apps/ui_shell as the build context so the locally
# produced `build/` dir is included regardless of the repo-root
# .dockerignore (which excludes build/ for the python images).
FROM dibaso/ui-shell:local
COPY build /app/build
