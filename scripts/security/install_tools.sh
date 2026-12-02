#!/usr/bin/env bash
# Installs the security tools for .github/workflows/security.yml (plan 181 P0-S5) into ${1:-.tools}:
# binaries at pinned versions verified by SHA256, Python tools from the hash-pinned requirements.txt.
# Never install from mutable tags (lesson of CVE-2026-33634). APACHE_2_0_REMINDER: see plan 181.
set -euo pipefail

DEST="${1:-.tools}"
BIN="$DEST/bin"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$BIN"

get() {
  curl -fsSL "$2" -o "$TMP/$1"
  echo "$3  $TMP/$1" | sha256sum --check --quiet
}

raw() {
  get "$1" "$2" "$3"
  install -m 0755 "$TMP/$1" "$BIN/$1"
}

tgz() {
  get "$1.tgz" "$2" "$3"
  mkdir -p "$TMP/$1.d"
  tar -xzf "$TMP/$1.tgz" -C "$TMP/$1.d"
  install -m 0755 "$(find "$TMP/$1.d" -type f -name "$1" | head -n 1)" "$BIN/$1"
}

GH=https://github.com
raw opengrep "$GH/opengrep/opengrep/releases/download/v2.1.0/opengrep_linux_x86" d6a68a84c01a3d8ee933f60847decf1b4d0fd7791a26833b32b95922baf28974
raw osv-scanner "$GH/google/osv-scanner/releases/download/v2.7.1/osv-scanner_linux_amd64" fb7dab19a8bd9bbe5c3189f09d4b7ee1820c9553a23bac202648a56efd2f6ee8
raw hadolint "$GH/hadolint/hadolint/releases/download/v2.15.1/hadolint-linux-x86_64" c7187db94eeeeca956519a6af171adc31453941a1e777961f6e680f697c8c507
tgz gitleaks "$GH/gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_linux_x64.tar.gz" 551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb
tgz actionlint "$GH/rhysd/actionlint/releases/download/v1.7.12/actionlint_1.7.12_linux_amd64.tar.gz" 8aca8db96f1b94770f1b0d72b6dddcb1ebb8123cb3712530b08cc387b349a3d8
tgz cargo-deny "$GH/EmbarkStudios/cargo-deny/releases/download/0.22.2/cargo-deny-0.22.2-x86_64-unknown-linux-musl.tar.gz" 9f831cfb5d03a5093c0810091a7bd3b5e4724a1288cbe5718d8ce8cef2590adf
tgz syft "$GH/anchore/syft/releases/download/v1.57.2/syft_1.57.2_linux_amd64.tar.gz" ad92bd3ec1b94a3df01d4d0aec199afa9c42b72e86da436ff5f837914d32706b
tgz zizmor "$GH/zizmorcore/zizmor/releases/download/v1.33.1/zizmor-x86_64-unknown-linux-gnu.tar.gz" 3e6a301c7a820a2501915f5a9de8c0486da82bdec7965f068477538a98743d43

python3 -m venv "$DEST/venv"
"$DEST/venv/bin/pip" install --quiet --require-hashes -r "$(dirname "$0")/requirements.txt"
for tool in checkov ruff; do ln -sf "../venv/bin/$tool" "$BIN/$tool"; done
