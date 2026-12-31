#!/usr/bin/env python3
"""Fail if reports/results.json disagrees with reports/parity.md or kit.pin."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "reports" / "results.json"
PARITY = ROOT / "reports" / "parity.md"
PIN = ROOT / "kit.pin"

PARITY_LINE = {
    "cases": re.compile(r"^- Cases: (\d+)$"),
    "match": re.compile(r"^- C# golden match: (\d+)$"),
    "pending": re.compile(r"^- C# golden pending: (\d+)$"),
    "mismatch": re.compile(r"^- Mismatches / errors: (\d+)$"),
}
KIT_TAG_LINE = re.compile(r"pinned kit `([^`]+)`")


def pin_tag() -> str:
    if not PIN.is_file():
        raise SystemExit("missing kit.pin")
    for line in PIN.read_text(encoding="utf-8").splitlines():
        if line.startswith("tag "):
            tag = line.split(" ", 1)[1].strip()
            if tag:
                return tag
    raise SystemExit("kit.pin must set tag")


def parity_md_totals(text: str) -> tuple[str, dict[str, int]]:
    kit_tag = None
    totals: dict[str, int] = {}
    for line in text.splitlines():
        if kit_tag is None:
            match = KIT_TAG_LINE.search(line)
            if match:
                kit_tag = match.group(1)
        for key, pattern in PARITY_LINE.items():
            found = pattern.match(line)
            if found:
                totals[key] = int(found.group(1))
    missing = [key for key in PARITY_LINE if key not in totals]
    if kit_tag is None:
        raise SystemExit("reports/parity.md is missing the pinned kit tag")
    if missing:
        raise SystemExit(f"reports/parity.md is missing totals: {', '.join(missing)}")
    return kit_tag, totals


def main() -> int:
    if not RESULTS.is_file():
        print("missing reports/results.json", file=sys.stderr)
        return 1
    if not PARITY.is_file():
        print("missing reports/parity.md", file=sys.stderr)
        return 1

    payload = json.loads(RESULTS.read_text(encoding="utf-8"))
    results_tag = payload.get("kit_tag")
    parity = payload.get("parity")
    if not isinstance(results_tag, str) or not results_tag:
        print("reports/results.json kit_tag must be a non-empty string", file=sys.stderr)
        return 1
    if not isinstance(parity, dict):
        print("reports/results.json parity must be an object", file=sys.stderr)
        return 1

    md_tag, md_totals = parity_md_totals(PARITY.read_text(encoding="utf-8"))
    expected_tag = pin_tag()
    errors: list[str] = []

    if results_tag != expected_tag:
        errors.append(
            f"results.json kit_tag {results_tag!r} != kit.pin tag {expected_tag!r}"
        )
    if md_tag != expected_tag:
        errors.append(
            f"parity.md kit tag {md_tag!r} != kit.pin tag {expected_tag!r}"
        )
    if results_tag != md_tag:
        errors.append(
            f"results.json kit_tag {results_tag!r} != parity.md kit tag {md_tag!r}"
        )

    for key in ("cases", "match", "mismatch", "pending"):
        results_value = parity.get(key)
        md_value = md_totals[key]
        if results_value != md_value:
            errors.append(
                f"parity.{key}: results.json={results_value!r} parity.md={md_value}"
            )

    if errors:
        print("results.json and parity.md disagree:", file=sys.stderr)
        for error in errors:
            print(f"  {error}", file=sys.stderr)
        return 1

    print(
        "ok: results.json agrees with parity.md "
        f"(kit {expected_tag}, cases={md_totals['cases']} match={md_totals['match']} "
        f"mismatch={md_totals['mismatch']} pending={md_totals['pending']})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
