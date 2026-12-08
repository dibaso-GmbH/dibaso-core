#!/usr/bin/env bash
# Print a Keycloak access token for the demo user (password grant); override via KEYCLOAK_BASE, REALM, CLIENT_ID, USERNAME, PASSWORD.
set -euo pipefail

KEYCLOAK_BASE="${KEYCLOAK_BASE:-http://localhost:8080}"
REALM="${REALM:-dibaso}"
CLIENT_ID="${CLIENT_ID:-dibaso-local}"
USERNAME="${USERNAME:-demo}"
PASSWORD="${PASSWORD:-demo}"

curl -fsS \
  -X POST "${KEYCLOAK_BASE}/realms/${REALM}/protocol/openid-connect/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=password" \
  -d "client_id=${CLIENT_ID}" \
  -d "username=${USERNAME}" \
  -d "password=${PASSWORD}" \
  | .venv/bin/python3 -c 'import json,sys; print(json.load(sys.stdin)["access_token"])'
