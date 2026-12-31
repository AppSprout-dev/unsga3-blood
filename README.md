# unsga3-blood

U-NSGA-III spike: port **only** Deb fast non-dominated sorting from
[AppSprout-dev/Unsga3](https://github.com/AppSprout-dev/Unsga3) at
`383392d18d19e70d94eefd887abb104217595782` to Blood.

Pinned Blood version: **0.0.28** (`package.blood` `toolchain: "0.0.28"`).

C# is the reference for semantics. This repository does **not** build or run C#.
The Unsga3 C# team owns golden JSON and the C# benchmark column.

Fixtures live in the shared kit
[AppSprout-dev/unsga3-bench-kit](https://github.com/AppSprout-dev/unsga3-bench-kit)
at annotated tag `bench-kit-v1.1`. This repository pins that tag, the annotated
tag object, the kit commit, and the SHA-256 of `MANIFEST.sha256` in
[`kit.pin`](kit.pin). It does not vendor a second copy of the fixture data.

## Install Blood 0.0.28

```sh
curl -fsSL https://blood-lang.org/install.sh | sh -s -- --version 0.0.28
export PATH="$HOME/.blood/bin:$PATH"
blood --version   # blood 0.0.28
```

Or install the GitHub release archive `blood-0.0.28-linux-x86_64.tar.gz` after
checking it against `SHA256SUMS.txt`.

## Kit

```sh
bash scripts/fetch_kit.sh
```

Fetches `bench-kit-v1.1` into `.bench-kit/` (gitignored), checks the annotated
tag object, the pinned commit and tag, verifies the recorded `MANIFEST.sha256`
digest, runs `sha256sum -c`, and runs `python3 tools/kit_check.py verify`. Any
mismatch fails closed.

Format, f64 encoding, NaN/infinity tokens, and golden JSON schema:
kit `nds/v1/FORMAT.md` after the fetch.

## Tests

```sh
blood check
blood lint
blood test
```

`scripts/gate.sh` fetches and verifies the kit, runs those three (plain
`blood test` includes the Tape property tests), runs parity, validates
[`reports/results.json`](reports/results.json) with the kit checker, and fails
if that file disagrees with [`reports/parity.md`](reports/parity.md) or
[`kit.pin`](kit.pin). Run it before every push. GitHub Actions on `main` runs
the same `scripts/gate.sh`.

## CLI

```sh
bash scripts/fetch_kit.sh
blood run --release unsga3_blood.cli.main -- .bench-kit/nds/v1/cases/sort_assigns_rank_zero.nds
```

Prints one JSON line of fronts (index lists).

## Parity

```sh
python3 scripts/parity.py
```

Compares Blood output with kit `nds/v1/golden_csharp/<case>.json` for every
case. A missing golden or a front mismatch fails the gate. Hand-written goldens
taken from the C# **tests** (not from a C# run) live in kit
`nds/v1/golden_from_csharp_tests/`. Report: [`reports/parity.md`](reports/parity.md).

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
`sort` on kit `nds/v1/bench/bench_m3_n{100,1000,5000}.nds`.
C# numbers are `pending (Unsga3)`. Report: [`reports/bench.md`](reports/bench.md).
Machine-readable results: [`reports/results.json`](reports/results.json),
checked with kit `tools/kit_check.py results`. The Blood timings in this
repository were measured on a cloud VM (Intel Xeon, 4 cores) and are not
comparable to C#. Same-machine numbers will come from the shared four-port
runner and be published in the bench kit under `results/`.

## CI

`.github/workflows/ci.yml` runs on push to `main` and on `workflow_dispatch`.
It installs Blood 0.0.28 from the release archive after `SHA256SUMS.txt`
verification, then runs `scripts/gate.sh`. `.github/workflows/nightly-drift.yml`
runs the same gate against the newest Blood release and only warns.

## What this spike does not cover

- Anything in U-NSGA-III other than non-dominated sorting: selection, survival,
  SBX, mutation, reference directions, normalization, hypervolume.
- Mutating `Individual.Rank` (C# `Sort` does; this port returns fronts only,
  matching `SortReadOnly` plus the same front order).
- Building or running Unsga3, a C# exporter, or a C# benchmark harness.
- Changing the Blood pin from CI. Nightly drift may warn; it does not edit `package.blood`.
- Network, TLS, crypto, or secrets.

## Blood notes

Compiler messages, doc mismatches, and gotchas: [`reports/blood-notes.md`](reports/blood-notes.md).
