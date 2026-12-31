#!/usr/bin/env bash
# Install a Blood release archive after SHA256SUMS verification.
# Usage: scripts/install_blood.sh [version]
# Default version is the pin in package.blood. Does not edit that pin.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ver="${1:-}"
if [[ -z "$ver" ]]; then
  ver="$(python3 - "$ROOT/package.blood" <<'PY'
import re
import sys
text = open(sys.argv[1], encoding="utf-8").read()
match = re.search(r'toolchain:\s*"([^"]+)"', text)
if not match:
    raise SystemExit("package.blood is missing toolchain pin")
print(match.group(1))
PY
)"
fi

platform="$(uname -sm)"
case "$platform" in
  "Linux x86_64") host=linux-x86_64 ;;
  "Linux aarch64") host=linux-arm64 ;;
  "Darwin arm64") host=macos-arm64 ;;
  *)
    echo "no prebuilt Blood $ver for this platform" >&2
    exit 1
    ;;
esac

if [[ -z "${HOME:-}" ]]; then
  echo "HOME is unset" >&2
  exit 1
fi

dest="$HOME/.blood"
archive="blood-${ver}-${host}.tar.gz"
base="https://github.com/anomalyco/blood/releases/download/v${ver}"
tmp="$(mktemp -d)"
cleanup() {
  rm -rf "$tmp"
}
trap cleanup EXIT

curl -fsSL "$base/$archive" -o "$tmp/$archive"
curl -fsSL "$base/SHA256SUMS.txt" -o "$tmp/SHA256SUMS.txt"
(
  cd "$tmp"
  grep "  ${archive}\$" SHA256SUMS.txt > archive.sha256
  sha256sum -c archive.sha256
)

mkdir -p "$tmp/install"
tar -xzf "$tmp/$archive" -C "$tmp/install"
if [[ ! -x "$tmp/install/blood" || ! -s "$tmp/install/std-store/sysroot.k2" ]]; then
  echo "archive is missing blood or std-store" >&2
  exit 1
fi

rm -rf "$dest"
mkdir -p "$dest"
# Keep the extracted tree together: blood and std-store.
cp -a "$tmp/install/." "$dest/"
export PATH="$dest:$PATH"
"$dest/blood" --version
echo "installed Blood $ver"
