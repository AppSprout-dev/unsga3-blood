#!/usr/bin/env bash
# Pre-push gate: Blood check, lint, tests (including Tape properties), and parity.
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

echo "== parity vs fixtures/golden_csharp and C# test asserts =="
python3 scripts/parity.py

echo "gate: ok"
