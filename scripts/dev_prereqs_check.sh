#!/usr/bin/env bash
# Exit 1 unless every local prerequisite tool (docker, uv, Rust, Node, opa, cosign, syft, ...) is on PATH.
set -euo pipefail

ok=0
warn=0

need_cmd() {
  local cmd="$1"
  local hint="$2"
  if command -v "$cmd" >/dev/null 2>&1; then
    printf '[ok]   %s\n' "$cmd"
    ok=$((ok + 1))
  else
    printf '[miss] %s -> %s\n' "$cmd" "$hint"
    warn=$((warn + 1))
  fi
}

echo "Checking local developer prerequisites..."

need_cmd docker "Install Docker Engine/Desktop"
if docker compose version >/dev/null 2>&1; then
  echo "[ok]   docker compose"
  ok=$((ok + 1))
else
  echo "[miss] docker compose -> Install Docker Compose v2 plugin"
  warn=$((warn + 1))
fi

if command -v python >/dev/null 2>&1; then
  echo "[ok]   python"
  ok=$((ok + 1))
elif command -v python3 >/dev/null 2>&1; then
  echo "[ok]   python3"
  ok=$((ok + 1))
else
  echo "[miss] python/python3 -> Install Python 3.14+"
  warn=$((warn + 1))
fi

need_cmd uv "Install uv: https://docs.astral.sh/uv/getting-started/installation/"
need_cmd rustc "Install Rust toolchain (rustup): curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh"
need_cmd cargo "Install Rust toolchain (rustup): curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh"
need_cmd node "Install Node.js 22+ (for UI work)"
need_cmd npm "Install npm (usually bundled with Node.js packages)"
need_cmd corepack "Enable Corepack for pnpm: corepack enable"

need_cmd opa "Install OPA (admission policy): scripts/install_supply_chain_tools.sh"
need_cmd cosign "Install cosign (artifact signing): scripts/install_supply_chain_tools.sh"
need_cmd syft "Install syft (CycloneDX SBOM): scripts/install_supply_chain_tools.sh"

if [[ $warn -gt 0 ]]; then
  echo
  echo "Prereq check failed: $warn missing required dependency(s), $ok present."
  exit 1
fi

echo
echo "All prerequisite tools are installed ($ok checks passed)."
