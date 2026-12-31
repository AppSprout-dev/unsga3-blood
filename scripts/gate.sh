#!/usr/bin/env bash
# Pre-push gate: fetch the pinned kit, Blood check/lint/test, parity, results JSON, and report agreement.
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
test_log="$(mktemp)"
set +e
blood test 2>&1 | tee "$test_log"
test_status=${PIPESTATUS[0]}
set -e
if [[ "$test_status" -ne 0 ]]; then
  rm -f "$test_log"
  exit "$test_status"
fi
if [[ -n "${CI_WORK_COUNT_PATH:-}" ]]; then
  python3 - "$test_log" "$CI_WORK_COUNT_PATH" <<'PY'
import json
import re
import sys

text = open(sys.argv[1], encoding="utf-8").read()
matches = list(re.finditer(
    r"executed=(\d+)\s+passed=(\d+)\s+failed=(\d+)(?:\s+skipped=\d+)?(?:\s+refused=\d+)?(?:\s+cached=(\d+))?",
    text,
))
if not matches:
    raise SystemExit("blood test summary line missing; cannot write work count")
executed = int(matches[-1].group(1))
cached = int(matches[-1].group(4) or 0)
# Cached verdicts still mean those tests were selected and accepted.
count = executed + cached
with open(sys.argv[2], "w", encoding="utf-8") as out:
    json.dump({"executed": count}, out)
    out.write("\n")
print(f"work count: executed={count}")
PY
fi
rm -f "$test_log"

echo "== parity vs kit golden_csharp and C# test asserts =="
python3 scripts/parity.py

echo "== validate reports/results.json with kit_check =="
python3 .bench-kit/tools/kit_check.py results reports/results.json

echo "== results.json agrees with parity.md =="
python3 scripts/check_results_parity.py

echo "gate: ok"
