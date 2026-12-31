# Benchmark: Blood non-dominated sort

Only the Blood side was measured in this repository.
The C# column is **pending (Unsga3)**.

## Command

Optimized Blood build (`blood build`, not `blood run`):

```sh
blood build unsga3_blood.bench.main -o ./unsga3_blood_bench
./unsga3_blood_bench fixtures/bench/<file>.nds 3 12
```

The binary loads the fixture once, runs `WARMUP` untimed sorts, then prints
`12` timed samples in nanoseconds (`std.perf.now_ns()` around `sort` only).
Reproduce with `python3 scripts/bench.py`.

C# team: run the same fixture files, Release build, same warmup and run count,
and time only `NonDominatedSort.Sort` (or `SortReadOnly`) after the population is built.

## Inputs

- `fixtures/bench/bench_m3_n100.nds` — M=3, N=100, generator seed 1
- `fixtures/bench/bench_m3_n1000.nds` — M=3, N=1000, generator seed 1
- `fixtures/bench/bench_m3_n5000.nds` — M=3, N=5000, generator seed 1

See `fixtures/README.md` for the file format and generator.

## Machine

- CPU model: Intel(R) Xeon(R) Processor
- Cores (os.cpu_count): 4
- OS: Linux-6.12.120+-x86_64-with-glibc2.39
- Blood: blood 0.0.28 (#de7e0ab5, store vintage #b6a0044a)
- .NET: unknown (C# not run here)
- C# SHA to use: `383392d18d19e70d94eefd887abb104217595782`

Warmup: 3. Measured runs per cell: 12.

## Results

| case | runs | Blood median | Blood min | Blood max | Blood IQR (Q1–Q3) | C# |
|---|---|---|---|---|---|---|
| bench_m3_n100 | 12 | 0.053 ms | 0.048 ms | 0.064 ms | 0.050 ms – 0.055 ms | pending (Unsga3) |
| bench_m3_n1000 | 12 | 11.106 ms | 11.064 ms | 11.254 ms | 11.075 ms – 11.128 ms | pending (Unsga3) |
| bench_m3_n5000 | 12 | 246.000 ms | 232.972 ms | 261.962 ms | 241.709 ms – 250.628 ms | pending (Unsga3) |

Raw Blood samples (nanoseconds):

- bench_m3_n100: [63994, 58543, 54727, 53171, 52509, 52551, 50939, 50489, 49692, 55336, 48675, 48483]
- bench_m3_n1000: [11166380, 11253852, 11130779, 11124256, 11076762, 11092337, 11068094, 11063638, 11127336, 11067863, 11118733, 11080653]
- bench_m3_n5000: [232971611, 249646307, 243239681, 236060691, 245703822, 261961619, 237116475, 253571888, 259190716, 248063350, 243780981, 246296819]

## Likely limiter

The sort is Deb's O(N^2 M) pairwise scan plus front peeling.
N=5000 is 12.5e6 pair comparisons at M=3, each touching objective vectors.
That is compute-bound on this VM if the working set stays in cache;
allocation of `S[p]` lists grows with domination edges.
This report does not include a profiler run, so the limiter is not measured:
treat compute vs allocation as unknown beyond the algorithmic shape.

No faster/slower claim versus C# is made: C# was not measured.

## Unknown

- C# timings for every cell
- .NET version used by the C# team
- Measured limiter (compute vs memory vs allocation)
