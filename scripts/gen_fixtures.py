#!/usr/bin/env python3
"""Write nds-fixture v1 files. Fixture values are the source of truth, not the RNG."""

from __future__ import annotations

import math
import os
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "fixtures" / "cases"
BENCH = ROOT / "fixtures" / "bench"


def encode_f64(x: float) -> str:
    if math.isnan(x):
        return "nan"
    if math.isinf(x):
        return "-inf" if x < 0.0 else "inf"
    # 17 significant digits round-trip IEEE-754 binary64.
    return format(x, ".17g")


def write_case(path: Path, points: list[tuple[list[float], float]], comment: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    m = 0 if not points else len(points[0][0])
    for objs, _cv in points:
        if len(objs) != m:
            raise ValueError(f"{path}: mixed objective lengths")
    lines = [
        "# nds-fixture 1",
        f"# {comment}",
        f"n {len(points)}",
        f"m {m}",
    ]
    for objs, cv in points:
        toks = [encode_f64(v) for v in objs] + [encode_f64(cv)]
        lines.append(" ".join(toks))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def csharp_unit_cases() -> None:
    write_case(
        CASES / "dominates_simple.nds",
        [([1.0, 1.0], 0.0), ([2.0, 2.0], 0.0)],
        "C# NonDominatedSortTests.Dominates_simple_biobjective",
    )
    write_case(
        CASES / "sort_assigns_rank_zero.nds",
        [([1.0, 3.0], 0.0), ([2.0, 2.0], 0.0), ([3.0, 1.0], 0.0), ([3.0, 3.0], 0.0)],
        "C# NonDominatedSortTests.Sort_assigns_rank_zero_to_front",
    )
    write_case(
        CASES / "constraint_prefers_feasible.nds",
        [([5.0, 5.0], 0.0), ([0.0, 0.0], 2.0)],
        "C# NonDominatedSortTests.Constraint_domination_prefers_feasible",
    )
    write_case(
        CASES / "equal_cv.nds",
        [([0.0, 0.0], 1.5), ([1.0, 1.0], 1.5)],
        "C# NonDominatedSortTests.Equal_constraint_violation_is_mutually_non_dominated",
    )
    write_case(
        CASES / "equal_cv_smaller_violation.nds",
        [([0.0, 0.0], 1.5), ([1.0, 1.0], 1.5 + 1e-6)],
        "C# Equal_constraint_violation follow-up: strictly smaller violation dominates",
    )
    write_case(
        CASES / "nan_objectives.nds",
        [
            ([math.nan, 1.0], 0.0),
            ([1.0, math.nan], 0.0),
            ([0.5, 0.5], 0.0),
            ([math.nan, math.nan], 0.0),
        ],
        "C# OperatorAndHardeningTests.Nan_objectives_and_constraints_preserve_strict_partial_order_without_crashing",
    )
    write_case(
        CASES / "normalization_feasible_beats_infeasible.nds",
        [([1.0, 1.0], 0.0), ([0.0, 0.0], 1.0)],
        "C# NormalizationTests.Feasible_members_set_the_hyperplane sort assertion",
    )


def edge_cases() -> None:
    write_case(CASES / "empty.nds", [], "empty population")
    write_case(CASES / "one_point.nds", [([1.0, 2.0], 0.0)], "one point")
    write_case(
        CASES / "duplicates.nds",
        [([1.0, 1.0], 0.0), ([1.0, 1.0], 0.0), ([1.0, 1.0], 0.0)],
        "duplicates do not dominate each other",
    )
    write_case(
        CASES / "infinities.nds",
        [
            ([1.0, 1.0], 0.0),
            ([math.inf, 1.0], 0.0),
            ([1.0, -math.inf], 0.0),
            ([-math.inf, math.inf], 0.0),
        ],
        "infinities on objectives",
    )
    write_case(
        CASES / "nan_cv.nds",
        [([0.0, 0.0], 1.0), ([0.0, 0.0], math.nan), ([9.0, 9.0], math.nan)],
        "NaN constraint violation is worse than any finite violation; NaNs tie",
    )
    write_case(
        CASES / "neg_zero.nds",
        [([0.0, -0.0], 0.0), ([-0.0, 0.0], -0.0)],
        "signed zeros compare equal",
    )


def random_population(n: int, m: int, seed: int) -> list[tuple[list[float], float]]:
    rng = random.Random(seed)
    points: list[tuple[list[float], float]] = []
    for _ in range(n):
        objs = [rng.random() for _ in range(m)]
        if rng.random() < 0.2:
            cv = rng.random() * 2.0
        else:
            cv = 0.0
        points.append((objs, cv))
    return points


def seeded_cases() -> None:
    for m in (2, 3, 5):
        for n in (10, 100, 1000):
            for seed in range(1, 16):
                write_case(
                    CASES / f"rand_m{m}_n{n}_s{seed}.nds",
                    random_population(n, m, seed),
                    f"seeded population M={m} N={n} seed={seed} generator=python.random.Random",
                )


def bench_cases() -> None:
    for n in (100, 1000, 5000):
        write_case(
            BENCH / f"bench_m3_n{n}.nds",
            random_population(n, 3, 1),
            f"benchmark input M=3 N={n} seed=1 generator=python.random.Random",
        )


def main() -> None:
    CASES.mkdir(parents=True, exist_ok=True)
    BENCH.mkdir(parents=True, exist_ok=True)
    csharp_unit_cases()
    edge_cases()
    seeded_cases()
    bench_cases()
    n_cases = len(list(CASES.glob("*.nds")))
    n_bench = len(list(BENCH.glob("*.nds")))
    print(f"wrote {n_cases} case fixtures and {n_bench} bench fixtures")


if __name__ == "__main__":
    main()
