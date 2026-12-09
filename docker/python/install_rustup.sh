#!/bin/sh
# Installs the minimal stable Rust toolchain for the PyO3 build from a pinned rustup-init whose SHA256 is checked first (plan 191 F_containers).
set -eu
version=1.29.3
case "$(dpkg --print-architecture)" in
  amd64) target=x86_64-unknown-linux-gnu sha=b1c8cb14e30889e7e2999e6b69e62d9e9b9ffc0f4df8180564d306d9680e6c55 ;;
  arm64) target=aarch64-unknown-linux-gnu sha=9f608c142e0e38a78957d0661ba1dfaf0b6fb37184cfaa4b9a0aa57af6184282 ;;
  *) echo "unsupported architecture: $(dpkg --print-architecture)" >&2; exit 1 ;;
esac
curl --proto '=https' --tlsv1.2 -sSfo /tmp/rustup-init "https://static.rust-lang.org/rustup/archive/$version/$target/rustup-init"
echo "$sha  /tmp/rustup-init" | sha256sum -c -
chmod +x /tmp/rustup-init
/tmp/rustup-init -y --no-modify-path --profile minimal --default-toolchain stable
rm /tmp/rustup-init
rustc --version
cargo --version
