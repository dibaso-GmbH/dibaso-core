#!/usr/bin/env bash
# First local start: create .env, install trust-pipeline tools, check prerequisites, start the stack, smoke test.
set -euo pipefail

if [[ ! -f ".env" ]]; then
  echo "No .env found; copying from .env.example"
  cp .env.example .env
fi

echo "Installing extension trust-pipeline tooling (opa, cosign, syft)..."
./scripts/install_supply_chain_tools.sh

echo "Checking local prerequisites..."
./scripts/dev_prereqs_check.sh

echo "Starting stack..."
docker compose -f compose/docker-compose.yml up -d --build

echo "Optional: enable the 'full' profile (OpenSearch + Knowledge Service)"
echo "  docker compose -f compose/docker-compose.yml --profile full up -d --build"

echo "Running smoke test..."
./scripts/smoke_test.sh
