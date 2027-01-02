# Blood notes

## 0.0.30

Pinned Blood is now **0.0.30** (`blood 0.0.30 (#b47e811c, store vintage #0a10e4f8)`).
The 0.0.28 notes below still describe the port as written.

- Blood 0.0.30 raised `OLDEST_CHECKOUT_PIN` to `0.0.30`. A checkout whose
  `package.blood` pin is older than that floor is refused unless the command is
  prefixed with `BLOOD_TOOLCHAIN=local` (or an explicit older `BLOOD_TOOLCHAIN`).
- Nightly drift hit that floor on 0.0.30 while the repo pin was still 0.0.28:
  `./package.blood pins Blood 0.0.28, which is older than the minimum allowed checkout pin 0.0.30`.
- After the pin bump, `scripts/gate.sh` on 0.0.30 passed unchanged: check, lint,
  test, and parity 148/148. No Blood source edits were required.
- `blood rewrite --to 0.0.30 --from 0.0.28` preview proposed only the
  `package.blood` toolchain pin. `--apply` wrote that pin and nothing else.

## 0.0.28

Every item below was seen while pinning and using Blood **0.0.28**
(`blood 0.0.28 (#de7e0ab5, store vintage #b6a0044a)`).

## Docs vs this compiler

- `skills/blood/SKILL.md` at tag `v0.0.28` still says “The `v0.0.27` snapshot matches the syntax below.” The installed compiler is 0.0.28.
- The same skill’s manual install example still pins `ver=0.0.27`.
- Language reference says trailing `;` is optional. This spike writes no trailing semicolons.
- `blood guide testing` documents `(seed: u64)` and `(seed: u64, mut t: std.Tape)`. That matched 0.0.28. Default Tape tests ran 8 seeds (0–7).
- `blood test --seeds 0:16` ran only seeded tests and **skipped** every unseeded unit test (`skipped ...: not a seeded test`). The gate therefore runs plain `blood test`, which executes both unit tests and Tape properties.

## Compiler / language surprises

- `let mut x = ...` is refused: `` `let mut` was removed; write `let` instead (locals are mutable until borrowed) `` (`old_syntax`). Locals are mutable with plain `let`.
- A test body must return `()`. `dbg(x)` returns `x`, so a trailing `dbg(...)` is `type_mismatch`. The checker says to write `let _ = dbg(...)`.
- `dbg(s)` moves `s`. Using `s` afterwards is `use_after_move`; clone first if the value is still needed.
- `blood map --sig 'std.f64*'` works only inside a package. Outside a project, store-opening verbs fail.
- `blood toolchain list` printed `no toolchains installed` even though `~/.blood/blood` was 0.0.28 from the release archive. `blood toolchain use 0.0.28` still wrote the pin.
- `std.os.args()` omits the program name: `args[0]` is the first user argument.
- Indexes are `u64`. `Vec.filled(n, 0)` left the element type open (`untyped_literal` / `Vec<?0>`). Annotate `let n_dom: Vec<u64> = Vec.filled(n, 0)`.
- `std.num.parse_f64` fails `std.Malformed` and needs `?` (or `catch`). A bare call is `unhandled_failure`.
- `std.num.parse_u64` also fails `std.Overflow`, not only `std.Malformed`.
- Returning a failing call without `?` (`compare_pareto(...)` as the last expression of a `fails` function) is still `unhandled_failure`.
- A `catch` arm `_ => ...` after a complete match of the only error type is `unreachable_catch_arm`.
- `blood lint` warned `clone_in_loop` when the bench cloned a `Vec` that `sort` already borrows. Parameters borrow by default.
- `blood lint` warned `unwired_export` for `pub fn dominates` because only tests called it. It is `priv` in this package; tests in the same namespace still call it.
- Copy-only structs (`ObjectiveLengthMismatch`, `BadFixture`) drew `unmarked_copy` advice until `@derive(Copy)`.
- Needless `.clone()` on a `Vec` passed to a read-borrow parameter is lint advice `needless_clone`.

## Floats and text

- `std.f64.is_nan`, `NAN`, `INFINITY`, and `NEG_INFINITY` exist and matched the NaN/Inf rules needed here.
- IEEE comparisons: `NaN < x`, `NaN > x`, and `NaN == x` are all false. `NaN <= 0.0` is false, so a NaN constraint violation is infeasible, matching C# `IsFeasible`.
- `std.num.parse_f64` accepted `nan`, `NaN`, `inf`, `Infinity`, `-inf`, `-Infinity`, `+inf`, `1e+20`, and `.17g` round-trip decimals used in the fixtures.
- `"$x"` for `f64` printed `0.1`, `0.3333333333333333`, `1.5e-6`, `1e20`, `1e-20`, and `-0.0`. Fixtures still use `.17g` / explicit tokens rather than Blood `Show`.

## Runtime / CLI

- `blood run --release ENTRY -- args` passes `args` through to `std.os.args()`.
- `blood run` (no `--release`) is unoptimized; `blood build` and `blood run --release` are optimized. Parity uses `--release`. The bench uses `blood build`.
- Integer overflow traps. Front bookkeeping uses `u64` counters; a decrement below zero would trap rather than wrap.
- `std.perf.now_ns()` needs no Clock service and was used for the bench samples.
