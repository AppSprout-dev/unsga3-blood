#!/usr/bin/env bash
# Fetch the pinned bench kit and fail closed on tag, commit, or manifest mismatch.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PIN="$ROOT/kit.pin"
KIT_DIR="$ROOT/.bench-kit"

if [[ ! -f "$PIN" ]]; then
  echo "missing kit.pin" >&2
  exit 1
fi

tag=""
tag_object=""
commit=""
manifest_sha256=""
url=""
while read -r key value; do
  [[ -z "${key}" || "${key}" == \#* ]] && continue
  case "$key" in
    tag) tag="$value" ;;
    tag_object) tag_object="$value" ;;
    commit) commit="$value" ;;
    manifest_sha256) manifest_sha256="$value" ;;
    url) url="$value" ;;
    *)
      echo "unknown kit.pin key: $key" >&2
      exit 1
      ;;
  esac
done < "$PIN"

if [[ -z "$tag" || -z "$tag_object" || -z "$commit" || -z "$manifest_sha256" || -z "$url" ]]; then
  echo "kit.pin must set tag, tag_object, commit, manifest_sha256, and url" >&2
  exit 1
fi

if [[ ! -d "$KIT_DIR/.git" ]]; then
  git clone --depth 1 --branch "$tag" "$url" "$KIT_DIR"
else
  git -C "$KIT_DIR" fetch --depth 1 origin "refs/tags/${tag}:refs/tags/${tag}"
  git -C "$KIT_DIR" checkout -q "$tag"
fi

actual_tag_type="$(git -C "$KIT_DIR" cat-file -t "refs/tags/${tag}")"
if [[ "$actual_tag_type" != "tag" ]]; then
  echo "kit tag is not an annotated tag: $tag ($actual_tag_type)" >&2
  exit 1
fi

actual_tag_object="$(git -C "$KIT_DIR" rev-parse "refs/tags/${tag}")"
if [[ "$actual_tag_object" != "$tag_object" ]]; then
  echo "kit tag object mismatch: expected $tag_object got $actual_tag_object" >&2
  exit 1
fi

actual_commit="$(git -C "$KIT_DIR" rev-parse "refs/tags/${tag}^{commit}")"
if [[ "$actual_commit" != "$commit" ]]; then
  echo "kit commit mismatch: expected $commit got $actual_commit" >&2
  exit 1
fi

head_commit="$(git -C "$KIT_DIR" rev-parse HEAD)"
if [[ "$head_commit" != "$commit" ]]; then
  echo "kit HEAD mismatch: expected $commit got $head_commit" >&2
  exit 1
fi

actual_tag="$(git -C "$KIT_DIR" describe --tags --exact-match HEAD)"
if [[ "$actual_tag" != "$tag" ]]; then
  echo "kit tag mismatch: expected $tag got $actual_tag" >&2
  exit 1
fi

actual_manifest="$(sha256sum "$KIT_DIR/MANIFEST.sha256" | awk '{print $1}')"
if [[ "$actual_manifest" != "$manifest_sha256" ]]; then
  echo "MANIFEST.sha256 hash mismatch: expected $manifest_sha256 got $actual_manifest" >&2
  exit 1
fi

(
  cd "$KIT_DIR"
  sha256sum -c MANIFEST.sha256 >/dev/null
)
python3 "$KIT_DIR/tools/kit_check.py" verify
echo "kit: $tag $commit manifest $manifest_sha256"
