# C# golden fronts (pending)

The Unsga3 C# team should write one file per fixture:

`fixtures/golden_csharp/<case-stem>.json`

for every `fixtures/cases/<case-stem>.nds`.

Each file is JSON **numbers only**: an array of fronts, each front an array of
0-based population indices in the order `NonDominatedSort.Sort` returns.

Until a file exists, `scripts/parity.py` reports `C# golden pending` for that case.
