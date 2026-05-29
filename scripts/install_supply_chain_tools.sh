#!/usr/bin/env bash
# Install the supply-chain / policy tooling required by the extension package
# trust pipeline (plan 165 Phase G): OPA (admission policy), cosign (artifact
# signing/verification), and syft (CycloneDX SBOM generation).
#
# These are single static binaries. They are installed into ${BIN_DIR}
# (default: ~/.local/bin), which must be on PATH. Re-running is idempotent.
#
# Usage:
#   scripts/install_supply_chain_tools.sh            # install missing tools
#   BIN_DIR=/usr/local/bin scripts/install_supply_chain_tools.sh
set -euo pipefail

BIN_DIR="${BIN_DIR:-$HOME/.local/bin}"
ARCH="$(uname -m)"
case "$ARCH" in
  x86_64|amd64) GOARCH="amd64" ;;
  aarch64|arm64) GOARCH="arm64" ;;
  *) echo "Unsupported architecture: $ARCH" >&2; exit 1 ;;
esac

mkdir -p "$BIN_DIR"

have() { command -v "$1" >/dev/null 2>&1; }

install_opa() {
  if have opa; then echo "[ok]   opa $(opa version | awk '/Version/{print $2}')"; return; fi
  echo "[..]   installing opa -> $BIN_DIR/opa"
  curl -sSfL --max-time 180 -o "$BIN_DIR/opa" \
    "https://openpolicyagent.org/downloads/latest/opa_linux_${GOARCH}_static"
  chmod +x "$BIN_DIR/opa"
  echo "[ok]   opa $($BIN_DIR/opa version | awk '/Version/{print $2}')"
}

install_cosign() {
  # Pin to the 2.x line: it supports offline keyed blob signing
  # (--tlog-upload=false). cosign 3.x removed the simple offline blob workflow
  # in favour of a transparency-log / signing-config flow that needs network.
  local COSIGN_VERSION="v2.4.3"
  if have cosign && cosign version 2>/dev/null | grep -q "$COSIGN_VERSION"; then
    echo "[ok]   cosign $COSIGN_VERSION"; return
  fi
  echo "[..]   installing cosign $COSIGN_VERSION -> $BIN_DIR/cosign"
  curl -sSfL --max-time 180 -o "$BIN_DIR/cosign" \
    "https://github.com/sigstore/cosign/releases/download/${COSIGN_VERSION}/cosign-linux-${GOARCH}"
  chmod +x "$BIN_DIR/cosign"
  echo "[ok]   cosign $COSIGN_VERSION installed"
}

install_syft() {
  if have syft; then echo "[ok]   syft $(syft version | awk '/Version/{print $2}')"; return; fi
  echo "[..]   installing syft -> $BIN_DIR/syft"
  curl -sSfL --max-time 180 https://raw.githubusercontent.com/anchore/syft/main/install.sh \
    | sh -s -- -b "$BIN_DIR" >/dev/null
  echo "[ok]   syft $($BIN_DIR/syft version | awk '/Version/{print $2}')"
}

install_opa
install_cosign
install_syft

case ":$PATH:" in
  *":$BIN_DIR:"*) ;;
  *) echo
     echo "NOTE: $BIN_DIR is not on your PATH. Add this to your shell profile:"
     echo "  export PATH=\"$BIN_DIR:\$PATH\"" ;;
esac

echo
echo "Supply-chain tooling ready (opa, cosign, syft)."
