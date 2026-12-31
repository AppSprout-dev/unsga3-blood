# Benchmark: Blood non-dominated sort

Only the Blood side was measured in this repository.
The C# column is **pending (Unsga3)**.

## Command

Optimized Blood build (`blood build`, not `blood run`):

```sh
blood build unsga3_blood.bench.main -o ./unsga3_blood_bench
./unsga3_blood_bench .bench-kit/nds/v1/bench/<file>.nds 3 12
```

The binary loads the fixture once, runs `WARMUP` untimed sorts, then prints
`12` timed samples in nanoseconds (`std.perf.now_ns()` around `sort` only).
Reproduce with `python3 scripts/bench.py`.

C# team: run the same fixture files, Release build, same warmup and run count,
and time only `NonDominatedSort.Sort` (or `SortReadOnly`) after the population is built.

## Inputs

- kit `nds/v1/bench/bench_m3_n100.nds` — M=3, N=100, generator seed 1
- kit `nds/v1/bench/bench_m3_n1000.nds` — M=3, N=1000, generator seed 1
- kit `nds/v1/bench/bench_m3_n5000.nds` — M=3, N=5000, generator seed 1

See the kit `nds/v1/FORMAT.md` for the file format. Do not regenerate fixtures.

## Machine

These Blood timings were measured on a cloud VM and are not comparable to C#.
Same-machine numbers will come from the shared four-port runner and be
published in the bench kit under `results/`.

- CPU model: Intel(R) Xeon(R) Processor
- Cores: 4
- RAM: 16387336 kB
- OS: Linux 6.12.120+ x86_64
- Blood: blood 0.0.28 (#de7e0ab5, store vintage #b6a0044a)
- .NET: unknown (C# not run here)
- C# SHA to use: `383392d18d19e70d94eefd887abb104217595782`
- Kit tag: `bench-kit-v1`

Warmup: 3. Measured runs per cell: 12.

## Results

| case | runs | Blood median | Blood min | Blood max | Blood IQR (Q1–Q3) | C# |
|---|---|---|---|---|---|---|
| bench_m3_n100 | 12 | 0.061 ms | 0.047 ms | 0.092 ms | 0.052 ms – 0.083 ms | pending (Unsga3) |
| bench_m3_n1000 | 12 | 8.013 ms | 7.976 ms | 8.062 ms | 8.005 ms – 8.022 ms | pending (Unsga3) |
| bench_m3_n5000 | 12 | 230.388 ms | 227.956 ms | 232.917 ms | 229.376 ms – 231.324 ms | pending (Unsga3) |

Raw Blood samples (nanoseconds):

- bench_m3_n100: [83755, 83312, 81582, 92324, 85051, 58202, 52356, 50399, 48310, 47359, 58037, 63448]
- bench_m3_n1000: [8012812, 8012398, 7993137, 8049417, 8029250, 8013589, 8008500, 8062101, 8015911, 7976297, 7979831, 8019081]
- bench_m3_n5000: [229376625, 229193947, 229731951, 227955705, 232917060, 232032958, 231176258, 230644825, 229375736, 230130241, 230693916, 231766179]

## Likely limiter

The sort is Deb's O(N^2 M) pairwise scan plus front peeling.
N=5000 is 12.5e6 pair comparisons at M=3, each touching objective vectors.
That is compute-bound on this cloud VM if the working set stays in cache;
allocation of `S[p]` lists grows with domination edges.
This report does not include a profiler run, so the limiter is not measured:
treat compute vs allocation as unknown beyond the algorithmic shape.

No faster/slower claim versus C# is made: C# was not measured.

## Unknown

- C# timings for every cell
- .NET version used by the C# team
- Measured limiter (compute vs memory vs allocation)
