#!/bin/sh
set -eu

GARAGE_ACCESS_KEY="${GARAGE_ACCESS_KEY:-GK0123456789abcdef01234567}"
GARAGE_SECRET_KEY="${GARAGE_SECRET_KEY:-0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef}"
GARAGE_BUCKET="${GARAGE_BUCKET:-dibaso-artifacts}"
GARAGE_LAYOUT_ZONE="${GARAGE_LAYOUT_ZONE:-dc1}"
GARAGE_LAYOUT_CAPACITY="${GARAGE_LAYOUT_CAPACITY:-1G}"

GARAGE_CMD="garage -c /etc/garage.toml"

i=0
until ${GARAGE_CMD} status >/dev/null 2>&1; do
  i=$((i+1))
  if [ "$i" -ge 60 ]; then
    echo "Garage bootstrap failed: admin CLI could not reach Garage after 60 attempts" >&2
    exit 1
  fi
  sleep 2
done

NODE_ID="$(${GARAGE_CMD} status | awk '/NO ROLE ASSIGNED/ {print $1; exit}')"
if [ -n "$NODE_ID" ]; then
  ${GARAGE_CMD} layout assign -z "${GARAGE_LAYOUT_ZONE}" -c "${GARAGE_LAYOUT_CAPACITY}" "${NODE_ID}"
  ${GARAGE_CMD} layout apply --version 1
fi

if ! ${GARAGE_CMD} key info "${GARAGE_ACCESS_KEY}" >/dev/null 2>&1; then
  ${GARAGE_CMD} key import --yes -n "${GARAGE_ACCESS_KEY}" "${GARAGE_ACCESS_KEY}" "${GARAGE_SECRET_KEY}"
fi

if ! ${GARAGE_CMD} bucket info "${GARAGE_BUCKET}" >/dev/null 2>&1; then
  ${GARAGE_CMD} bucket create "${GARAGE_BUCKET}"
fi

${GARAGE_CMD} bucket allow --read --write --owner "${GARAGE_BUCKET}" --key "${GARAGE_ACCESS_KEY}" || true
${GARAGE_CMD} key allow --create-bucket "${GARAGE_ACCESS_KEY}" || true

echo "Garage bootstrap completed: key and bucket permissions are configured"
