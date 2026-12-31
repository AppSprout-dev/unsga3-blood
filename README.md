# unsga3-blood

U-NSGA-III spike: port **only** Deb fast non-dominated sorting from
[AppSprout-dev/Unsga3](https://github.com/AppSprout-dev/Unsga3) at
`383392d18d19e70d94eefd887abb104217595782` to Blood.

Pinned Blood version: **0.0.28** (`package.blood` `toolchain: "0.0.28"`).

C# is the reference for semantics. This repository does **not** build or run C#.
The Unsga3 C# team owns golden JSON and the C# benchmark column.

## Install Blood 0.0.28

```sh
curl -fsSL https://blood-lang.org/install.sh | sh -s -- --version 0.0.28
export PATH="$HOME/.blood:$PATH"
blood --version   # blood 0.0.28
```

Or install the GitHub release archive `blood-0.0.28-linux-x86_64.tar.gz` after
checking it against `SHA256SUMS.txt`.

## Tests

```sh
blood check
blood lint
blood test
```

`scripts/gate.sh` runs those three (plain `blood test` includes the Tape property
tests) and the parity script. Run it before every push.

## CLI and fixtures

Format, f64 encoding, NaN/infinity tokens, and golden JSON schema:
[`fixtures/README.md`](fixtures/README.md).

```sh
blood run --release unsga3_blood.cli.main -- fixtures/cases/sort_assigns_rank_zero.nds
```

Prints one JSON line of fronts (index lists).

## Parity

```sh
python3 scripts/parity.py
```

Compares Blood output with `fixtures/golden_csharp/<case>.json` when that file
exists. Missing C# goldens are reported as `C# golden pending`, not as a match.
Hand-written goldens taken from the C# **tests** (not from a C# run) live in
`fixtures/golden_from_csharp_tests/`. Report: [`reports/parity.md`](reports/parity.md).

### Float comparison policy

Parity compares **front index lists**, which are integers. Comparison is exact.
There is no float tolerance on the outputs.

Fixture inputs are IEEE-754 binary64 values written with round-trip decimal text
(`.17g`) or the tokens `nan`, `inf`, and `-inf`. A mismatch is never hidden and
never papered over by loosening a tolerance.

## Benchmark

```sh
python3 scripts/bench.py
```

Builds `unsga3_blood.bench.main` with `blood build` (optimized), then times
`sort` on `fixtures/bench/bench_m3_n{100,1000,5000}.nds`.
C# numbers are `pending (Unsga3)`. Report: [`reports/bench.md`](reports/bench.md).

## What this spike does not cover

- Anything in U-NSGA-III other than non-dominated sorting: selection, survival,
  SBX, mutation, reference directions, normalization, hypervolume.
- Mutating `Individual.Rank` (C# `Sort` does; this port returns fronts only,
  matching `SortReadOnly` plus the same front order).
- Building or running Unsga3, a C# exporter, or a C# benchmark harness.
- GitHub Actions CI (planned follow-up; CI should call `scripts/gate.sh`).
- Network, TLS, crypto, or secrets.

## Blood notes

Compiler messages, doc mismatches, and gotchas: [`reports/blood-notes.md`](reports/blood-notes.md).
