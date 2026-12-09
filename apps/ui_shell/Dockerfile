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

FROM node:22-bookworm-slim AS runtime
WORKDIR /app
ENV NODE_ENV=production
ENV PORT=4173
COPY --from=build /app/apps/ui_shell/build ./build
RUN npm install --omit=dev @sveltejs/kit@2
USER 10001:10001
HEALTHCHECK --interval=5s --timeout=3s --start-period=30s --retries=5 \
  CMD ["node", "-e", "fetch('http://localhost:4173/').then(r => process.exit(r.ok ? 0 : 1), () => process.exit(1))"]
EXPOSE 4173
CMD ["node", "build"]
