#!/usr/bin/env bash
# Idempotently bring up the dev-fast stack (compose/docker-compose.yml + dev-fast.yml, no demo seed) and wait until
# each backend's /health (UI shell: /) answers, so Playwright global-setup and the scenario runner never start cold.
# --build because the dibaso/*:local images are never pullable. Health does NOT prove RLS wiring or seed users.
#
#   scripts/ensure_dev_fast.sh [--budget 180]   # bring up + wait (seconds)
#   scripts/ensure_dev_fast.sh --status-only    # exit 0 if already up, 1 if not (no bring-up)
#
# Exit 0 healthy, 1 not healthy within the budget, 2 docker missing or unknown argument.
set -euo pipefail

BUDGET=180
STATUS_ONLY=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --budget) BUDGET="$2"; shift 2 ;;
    --status-only) STATUS_ONLY=1; shift ;;
    -h|--help) sed -n '2,9p' "$0"; exit 0 ;;
    *) echo "unknown arg: $1" >&2; exit 2 ;;
  esac
done

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

if ! command -v docker >/dev/null 2>&1; then
  echo "[ensure-dev-fast] docker not available" >&2
  exit 2
fi

compose() {
  docker compose \
    -f compose/docker-compose.yml \
    -f compose/docker-compose.dev-fast.yml \
    "$@"
}

probe() {
  local url="$1"
  local code
  code=$(curl -sf -o /dev/null -w "%{http_code}" --max-time 3 "$url" 2>/dev/null || echo "000")
  [[ "$code" =~ ^[23] ]] || [[ "$code" == "401" ]] || [[ "$code" == "403" ]]
}

PROBES=(
  "http://127.0.0.1:4173/"
  "http://127.0.0.1:8010/health"
  "http://127.0.0.1:8020/health"
  "http://127.0.0.1:8030/health"
)

all_healthy() {
  for url in "${PROBES[@]}"; do
    probe "$url" || return 1
  done
  return 0
}

if all_healthy; then
  echo "[ensure-dev-fast] already healthy"
  exit 0
fi

if [[ "$STATUS_ONLY" == "1" ]]; then
  echo "[ensure-dev-fast] not healthy (status-only mode)" >&2
  exit 1
fi

echo "[ensure-dev-fast] bringing up dev-fast stack…"
compose up -d --build --remove-orphans

DEADLINE=$(( $(date +%s) + BUDGET ))
ATTEMPT=0
while [[ $(date +%s) -lt $DEADLINE ]]; do
  ATTEMPT=$((ATTEMPT + 1))
  if all_healthy; then
    echo "[ensure-dev-fast] healthy after ${ATTEMPT} probe(s)"
    exit 0
  fi
  sleep 2
done

echo "[ensure-dev-fast] stack NOT healthy within ${BUDGET}s" >&2
for url in "${PROBES[@]}"; do
  if ! probe "$url"; then
    echo "  - UNHEALTHY: $url" >&2
  fi
done
compose ps >&2 || true
exit 1
