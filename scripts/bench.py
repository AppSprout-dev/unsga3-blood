#!/usr/bin/env python3
"""Benchmark the Blood non-dominated sort. C# column stays pending (Unsga3)."""

from __future__ import annotations

import os
import platform
import statistics
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / ".bench-kit"
BENCH_DIR = KIT / "nds" / "v1" / "bench"
REPORT = ROOT / "reports" / "bench.md"
BIN = ROOT / "unsga3_blood_bench"
ENTRY = "unsga3_blood.bench.main"
WARMUP = 3
RUNS = 12


def blood_bin() -> str:
    env = os.environ.get("BLOOD")
    if env:
        return env
    home = Path.home() / ".blood" / "blood"
    if home.is_file():
        return str(home)
    return "blood"


def cpu_model() -> str:
    try:
        text = Path("/proc/cpuinfo").read_text(encoding="utf-8")
    except OSError:
        return platform.processor() or "unknown"
    for line in text.splitlines():
        if line.lower().startswith("model name"):
            return line.split(":", 1)[1].strip()
    return "unknown"


def cpu_count() -> str:
    n = os.cpu_count()
    return str(n) if n is not None else "unknown"


def percentile(sorted_vals: list[float], p: float) -> float:
    if not sorted_vals:
        return float("nan")
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    k = (len(sorted_vals) - 1) * p
    lo = int(k)
    hi = min(lo + 1, len(sorted_vals) - 1)
    frac = k - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def build() -> None:
    cmd = [blood_bin(), "build", ENTRY, "-o", str(BIN)]
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"blood build failed:\n{proc.stderr or proc.stdout}")


def run_cell(fixture: Path) -> list[int]:
    cmd = [str(BIN), str(fixture), str(WARMUP), str(RUNS)]
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(
            f"bench binary failed on {fixture.name}:\n{proc.stderr or proc.stdout}"
        )
    samples = [int(line) for line in proc.stdout.splitlines() if line.strip()]
    if len(samples) != RUNS:
        raise RuntimeError(f"{fixture.name}: expected {RUNS} samples, got {len(samples)}")
    return samples


def fmt_ns(ns: float) -> str:
    return f"{ns / 1e6:.3f} ms"


def main() -> int:
    fixtures = [
        BENCH_DIR / "bench_m3_n100.nds",
        BENCH_DIR / "bench_m3_n1000.nds",
        BENCH_DIR / "bench_m3_n5000.nds",
    ]
    for f in fixtures:
        if not f.is_file():
            print(f"missing {f}", file=sys.stderr)
            return 1

    blood_ver = subprocess.check_output([blood_bin(), "--version"], text=True).strip()
    build()

    rows = []
    for fixture in fixtures:
        samples = run_cell(fixture)
        ordered = sorted(samples)
        med = statistics.median(ordered)
        q1 = percentile(ordered, 0.25)
        q3 = percentile(ordered, 0.75)
        rows.append(
            {
                "case": fixture.stem,
                "n": fixture.stem.split("_n")[-1],
                "runs": len(samples),
                "median": med,
                "min": ordered[0],
                "max": ordered[-1],
                "q1": q1,
                "q3": q3,
                "samples": samples,
            }
        )

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Benchmark: Blood non-dominated sort",
        "",
        "Only the Blood side was measured in this repository.",
        "The C# column is **pending (Unsga3)**.",
        "",
        "## Command",
        "",
        "Optimized Blood build (`blood build`, not `blood run`):",
        "",
        "```sh",
        f"blood build {ENTRY} -o ./unsga3_blood_bench",
        f"./unsga3_blood_bench .bench-kit/nds/v1/bench/<file>.nds {WARMUP} {RUNS}",
        "```",
        "",
        "The binary loads the fixture once, runs `WARMUP` untimed sorts, then prints",
        f"`{RUNS}` timed samples in nanoseconds (`std.perf.now_ns()` around `sort` only).",
        "Reproduce with `python3 scripts/bench.py`.",
        "",
        "C# team: run the same fixture files, Release build, same warmup and run count,",
        "and time only `NonDominatedSort.Sort` (or `SortReadOnly`) after the population is built.",
        "",
        "## Inputs",
        "",
        "- kit `nds/v1/bench/bench_m3_n100.nds` — M=3, N=100, generator seed 1",
        "- kit `nds/v1/bench/bench_m3_n1000.nds` — M=3, N=1000, generator seed 1",
        "- kit `nds/v1/bench/bench_m3_n5000.nds` — M=3, N=5000, generator seed 1",
        "",
        "See the kit `nds/v1/FORMAT.md` for the file format. Do not regenerate fixtures.",
        "",
        "## Machine",
        "",
        f"- CPU model: {cpu_model()}",
        f"- Cores (os.cpu_count): {cpu_count()}",
        f"- OS: {platform.platform()}",
        f"- Blood: {blood_ver}",
        "- .NET: unknown (C# not run here)",
        "- C# SHA to use: `383392d18d19e70d94eefd887abb104217595782`",
        "",
        f"Warmup: {WARMUP}. Measured runs per cell: {RUNS}.",
        "",
        "## Results",
        "",
        "| case | runs | Blood median | Blood min | Blood max | Blood IQR (Q1–Q3) | C# |",
        "|---|---|---|---|---|---|---|",
    ]
    for row in rows:
        lines.append(
            "| {case} | {runs} | {med} | {mn} | {mx} | {q1} – {q3} | pending (Unsga3) |".format(
                case=row["case"],
                runs=row["runs"],
                med=fmt_ns(row["median"]),
                mn=fmt_ns(row["min"]),
                mx=fmt_ns(row["max"]),
                q1=fmt_ns(row["q1"]),
                q3=fmt_ns(row["q3"]),
            )
        )
    lines += [
        "",
        "Raw Blood samples (nanoseconds):",
        "",
    ]
    for row in rows:
        lines.append(f"- {row['case']}: {row['samples']}")
    lines += [
        "",
        "## Likely limiter",
        "",
        "The sort is Deb's O(N^2 M) pairwise scan plus front peeling.",
        "N=5000 is 12.5e6 pair comparisons at M=3, each touching objective vectors.",
        "That is compute-bound on this VM if the working set stays in cache;",
        "allocation of `S[p]` lists grows with domination edges.",
        "This report does not include a profiler run, so the limiter is not measured:",
        "treat compute vs allocation as unknown beyond the algorithmic shape.",
        "",
        "No faster/slower claim versus C# is made: C# was not measured.",
        "",
        "## Unknown",
        "",
        "- C# timings for every cell",
        "- .NET version used by the C# team",
        "- Measured limiter (compute vs memory vs allocation)",
        "",
    ]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {REPORT}")
    for row in rows:
        print(
            f"{row['case']}: median={fmt_ns(row['median'])} "
            f"min={fmt_ns(row['min'])} max={fmt_ns(row['max'])}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
