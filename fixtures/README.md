# Fixture format (nds-fixture v1)

These files are the shared inputs for Blood and, later, the Unsga3 C# team.
The C# side is not built or run in this repository.

## File layout

UTF-8 text, one case per file.

```
# nds-fixture 1
# optional comment
n <N>
m <M>
<obj_0> <obj_1> ... <obj_{M-1}> <constraint_violation>
...
```

- Blank lines and lines whose first non-whitespace character is `#` are ignored.
- The first two data lines must be `n <N>` then `m <M>` (`N` and `M` are decimal integers).
- Exactly `N` point lines follow.
- Each point line has exactly `M + 1` tokens: `M` objectives, then the aggregate constraint violation.
- Tokens are separated by ASCII whitespace.
- Empty population: `n 0` and `m <M>` (this repo writes `m 2` for the empty case) and no point lines.

`constraint_violation <= 0` is feasible, matching C# `Individual.IsFeasible`.
A NaN violation is infeasible.

## f64 encoding

Finite values are written with Python `format(x, ".17g")`, which round-trips IEEE-754 binary64.
Readers must parse tokens as IEEE-754 binary64, not as decimal32/64.

Special tokens (exact spelling):

| Token | Value |
|---|---|
| `nan` | NaN |
| `inf` | +Infinity |
| `-inf` | -Infinity |

Readers may also accept `NaN`, `Infinity`, `+inf`, `+Infinity`, and `-Infinity`.
Writers in this repo emit only `nan`, `inf`, and `-inf`.

Signed zero may appear as `-0` or `-0.0`. `-0.0 == 0.0`.

## Golden JSON schema (C# team)

Path: `fixtures/golden_csharp/<case-stem>.json`

One file per fixture `fixtures/cases/<case-stem>.nds`.

The file is JSON containing **numbers only**: an array of fronts, each front an array of
0-based indices into that fixture's population, in the order C# `NonDominatedSort.Sort` returns.

```json
[[0, 1, 2], [3]]
```

Empty input:

```json
[]
```

No NaN or Infinity appears in golden JSON: fronts are integer index lists.
Do not wrap the array in an object.

## Goldens taken from the C# tests

Path: `fixtures/golden_from_csharp_tests/<case-stem>.json`

These are **not** C# run outputs. They record only assertions written in the C# tests
at commit `383392d18d19e70d94eefd887abb104217595782`. Schema:

```json
{
  "source": "taken from C# tests",
  "csharp_test": "Namespace.Class.Method",
  "checks": [
    {"front": 0, "indices": [2]},
    {"front": 0, "count": 3},
    {"front_count": 1}
  ]
}
```

A check may set `indices`, `count`, or `front_count`. Parity applies every listed check.

## Blood CLI

From the repository root, with Blood 0.0.28 on `PATH`:

```sh
blood run --release unsga3_blood.cli.main -- fixtures/cases/<case-stem>.nds
```

Stdout is one JSON line: the same array-of-index-lists schema as the C# goldens.
Example for `sort_assigns_rank_zero.nds`:

```sh
blood run --release unsga3_blood.cli.main -- fixtures/cases/sort_assigns_rank_zero.nds
```

The process exits nonzero if the fixture is malformed or two feasible points have
different objective lengths.

## Seeded populations

`fixtures/cases/rand_m{M}_n{N}_s{S}.nds` were generated with Python `random.Random(S)`:
each objective is `rng.random()` in `[0, 1)`; with probability 0.2 the point is
infeasible with `cv = rng.random() * 2`. After generation, the **file contents**
are the input. Do not regenerate from the seed when comparing languages.

Benchmark inputs live in `fixtures/bench/bench_m3_n{N}.nds` with the same generator and seed 1.
