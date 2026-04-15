#!/usr/bin/env bash
# Download libpostal data files (~2 GB).
#
# Usage:
#   bash scripts/download_libpostal_data.sh [TARGET_DIR]
#
# Default target: /var/lib/libpostal/data
#
# Prerequisites:
#   1. Install libpostal system library:
#      - Debian/Ubuntu: see https://github.com/openvenues/libpostal#installation
#      - macOS: brew install libpostal
#   2. Run this script ONCE to download the data files.
#   3. For Docker, mount the data directory as a volume.
#
# The data files are NOT checked into the repository (too large).
# CI builds that don't need libpostal should use the Cargo feature flag:
#   cargo build                       # without libpostal
#   cargo build --features libpostal  # with libpostal

set -euo pipefail

TARGET_DIR="${1:-/var/lib/libpostal/data}"

echo "==> Downloading libpostal data to: $TARGET_DIR"

if command -v libpostal_data &>/dev/null; then
    libpostal_data download all "$TARGET_DIR"
elif [ -f /usr/local/bin/libpostal_data ]; then
    /usr/local/bin/libpostal_data download all "$TARGET_DIR"
else
    echo "ERROR: libpostal_data command not found."
    echo "Install libpostal first: https://github.com/openvenues/libpostal#installation"
    exit 1
fi

echo "==> libpostal data downloaded to: $TARGET_DIR"
echo "==> Set LIBPOSTAL_DATA_DIR=$TARGET_DIR in your environment."
