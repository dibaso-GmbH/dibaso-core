# syntax=docker/dockerfile:1.7
FROM node:22-bookworm-slim AS deps
WORKDIR /app
COPY package.json pnpm-workspace.yaml pnpm-lock.yaml ./
COPY apps/ui_shell/package.json apps/ui_shell/package.json
COPY packages/dibaso-ui-contracts/package.json packages/dibaso-ui-contracts/package.json
COPY packages/dibaso-grid/package.json packages/dibaso-grid/package.json
COPY packages/dibaso-ui-renderer/package.json packages/dibaso-ui-renderer/package.json
COPY packages/dibaso-chat/package.json packages/dibaso-chat/package.json
COPY packages/dibaso-formatting/package.json packages/dibaso-formatting/package.json
RUN corepack enable && pnpm install --frozen-lockfile

FROM deps AS build
COPY apps/ui_shell apps/ui_shell
COPY packages packages
WORKDIR /app/apps/ui_shell
RUN pnpm build

FROM caddy:2.11.9 AS runtime
COPY apps/ui_shell/Caddyfile /etc/caddy/Caddyfile
COPY --from=build /app/apps/ui_shell/build /srv
USER 10001:10001
HEALTHCHECK --interval=5s --timeout=3s --start-period=10s --retries=5 \
  CMD ["wget", "-q", "--spider", "http://127.0.0.1:4173/"]
EXPOSE 4173
CMD ["sh", "-c", "export DIBASO_API_BASE_URL=\"${DIBASO_API_BASE_URL:-http://core-api:8010}\" DIBASO_AGENT_API_BASE_URL=\"${DIBASO_AGENT_API_BASE_URL:-http://agent-api:8020}\" && exec caddy run --config /etc/caddy/Caddyfile --adapter caddyfile"]
