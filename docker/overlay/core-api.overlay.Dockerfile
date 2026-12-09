# Offline overlay: re-copy source into the prebuilt core-api image.
#
# The dev-fast images are baked (no bind mounts) and the build sandbox
# cannot reach deb.debian.org / pypi.org, so a normal rebuild fails at the
# apt layer. All dibaso packages are installed *editable* in the base
# image (.pth -> /app/libs, /app/examples), so simply overwriting the
# source tree is sufficient for pure-Python changes (no new dependencies).
#
# Build: docker build -f docker/overlay/core-api.overlay.Dockerfile -t dibaso/core-api:local .
FROM dibaso/core-api:local
COPY --chown=10001:10001 libs /app/libs
COPY --chown=10001:10001 apps /app/apps
COPY --chown=10001:10001 examples /app/examples
COPY --chown=10001:10001 infra/ai /app/infra/ai
