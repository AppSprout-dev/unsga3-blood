#!/usr/bin/env python3
"""Compare Blood fronts with kit C# goldens. Missing goldens and mismatches fail."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / ".bench-kit"
CASES = KIT / "nds" / "v1" / "cases"
GOLDEN_CS = KIT / "nds" / "v1" / "golden_csharp"
GOLDEN_TESTS = KIT / "nds" / "v1" / "golden_from_csharp_tests"
REPORT = ROOT / "reports" / "parity.md"
ENTRY = "unsga3_blood.cli.main"


def blood_bin() -> str:
    env = os.environ.get("BLOOD")
    if env:
        return env
    home = Path.home() / ".blood" / "blood"
    if home.is_file():
        return str(home)
    return "blood"


def run_blood(fixture: Path) -> list:
    cmd = [blood_bin(), "run", "--release", ENTRY, "--", str(fixture)]
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(
            f"Blood CLI failed on {fixture.name} (exit {proc.returncode}):\n"
            f"{proc.stderr or proc.stdout}"
        )
    line = proc.stdout.strip().splitlines()[-1]
    return json.loads(line)


def apply_test_checks(fronts: list, spec: dict) -> list[str]:
    errors: list[str] = []
    for check in spec.get("checks", []):
        if "front_count" in check:
            if len(fronts) != check["front_count"]:
                errors.append(
                    f"front_count: got {len(fronts)}, C# test wrote {check['front_count']}"
                )
        if "front" in check:
            k = check["front"]
            if k >= len(fronts):
                errors.append(f"missing front {k}")
                continue
            if "count" in check and len(fronts[k]) != check["count"]:
                errors.append(
                    f"front {k} count: got {len(fronts[k])}, C# test wrote {check['count']}"
                )
            if "indices" in check and fronts[k] != check["indices"]:
                errors.append(
                    f"front {k} indices: got {fronts[k]}, C# test wrote {check['indices']}"
                )
    return errors


def md_cell(value: object) -> str:
    text = json.dumps(value, separators=(",", ":")) if not isinstance(value, str) else value
    return text.replace("|", "\\|")


def main() -> int:
    if not CASES.is_dir():
        print("kit cases missing; run scripts/fetch_kit.sh", file=sys.stderr)
        return 1
    fixtures = sorted(CASES.glob("*.nds"))
    if not fixtures:
        print("no fixtures in kit nds/v1/cases", file=sys.stderr)
        return 1

    rows: list[tuple[str, str, str, str]] = []
    mismatches = 0
    pending = 0
    matched = 0
    test_golden_fail = 0
    test_golden_ok = 0

    for fixture in fixtures:
        stem = fixture.stem
        try:
            blood_fronts = run_blood(fixture)
        except Exception as exc:
            rows.append((stem, "C# golden pending", f"ERROR: {exc}", "error"))
            mismatches += 1
            continue

        golden_path = GOLDEN_CS / f"{stem}.json"
        if golden_path.is_file():
            csharp = json.loads(golden_path.read_text(encoding="utf-8"))
            csharp_cell = md_cell(csharp)
            if csharp == blood_fronts:
                match = "yes"
                matched += 1
            else:
                match = "NO"
                mismatches += 1
                print(
                    f"MISMATCH {stem}\n  C# fronts: {json.dumps(csharp)}\n  Blood fronts: {json.dumps(blood_fronts)}",
                    file=sys.stderr,
                )
        else:
            csharp_cell = "C# golden missing"
            match = "NO"
            pending += 1
            mismatches += 1
            print(f"MISSING golden for {stem}", file=sys.stderr)

        test_path = GOLDEN_TESTS / f"{stem}.json"
        if test_path.is_file():
            spec = json.loads(test_path.read_text(encoding="utf-8"))
            errs = apply_test_checks(blood_fronts, spec)
            if errs:
                match = "NO (C# test asserts)"
                csharp_cell = csharp_cell + "; test asserts failed: " + "; ".join(errs)
                test_golden_fail += 1
                mismatches += 1
            else:
                test_golden_ok += 1
                if match == "C# golden pending":
                    match = "C# golden pending; C# test asserts hold"

        rows.append((stem, csharp_cell, md_cell(blood_fronts), match))

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Parity: Blood vs C# goldens",
        "",
        "Blood CLI: `blood run --release unsga3_blood.cli.main -- .bench-kit/nds/v1/cases/<case>.nds`",
        "",
        "Fixtures and C# goldens come from the pinned kit `bench-kit-v1.1`.",
        "C# golden files live in the kit at `nds/v1/golden_csharp/` and are produced by the Unsga3 C# team.",
        "This repository does not build or run C#.",
        "",
        "Float comparison policy: fronts are integer index lists, so comparison is exact.",
        "No numeric tolerance is used. See the README.",
        "",
        f"- Cases: {len(fixtures)}",
        f"- C# golden match: {matched}",
        f"- C# golden pending: {pending}",
        f"- C# test-assert goldens checked: {test_golden_ok} ok, {test_golden_fail} failed",
        f"- Mismatches / errors: {mismatches}",
        "",
        "| case | C# fronts | Blood fronts | match |",
        "|---|---|---|---|",
    ]
    for case, csharp, blood, match in rows:
        lines.append(f"| {case} | {csharp} | {blood} | {match} |")
    lines.append("")
    REPORT.write_text("\n".join(lines), encoding="utf-8")

    print(
        f"parity cases={len(fixtures)} match={matched} pending={pending} "
        f"test_asserts_ok={test_golden_ok} test_asserts_fail={test_golden_fail} "
        f"mismatches={mismatches}"
    )
    print(f"wrote {REPORT}")
    return 1 if mismatches else 0


if __name__ == "__main__":
    sys.exit(main())
