#!/usr/bin/env bash
# Pre-push gate: fetch the pinned kit, Blood check/lint/test, parity, and results JSON.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

if [[ -x "${HOME}/.blood/blood" ]]; then
  export PATH="${HOME}/.blood:${PATH}"
fi

echo "== fetch and verify bench kit =="
bash scripts/fetch_kit.sh

echo "== blood check =="
blood check

echo "== blood lint =="
blood lint

echo "== blood test (includes property tests) =="
blood test

echo "== parity vs kit golden_csharp and C# test asserts =="
python3 scripts/parity.py

if [[ -f reports/results.json ]]; then
  echo "== validate reports/results.json with kit_check =="
  python3 .bench-kit/tools/kit_check.py results reports/results.json
fi

echo "gate: ok"
