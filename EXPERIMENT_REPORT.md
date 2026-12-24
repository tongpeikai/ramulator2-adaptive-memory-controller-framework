# Experimental Evaluation

## v1.1.0 quality-upgrade validation

The corrected implementation was rebuilt with maximum parallelism 2 and validated by
12 focused controller tests plus the existing regression guard. The regenerated matrix
contains 36 rows and 18 exact baseline/adaptive pairs. Representative seed-1 results
(cycles; mean read latency) are: sequential 5844/868.86 → 5780/794.63, random
9471/1408.01 → 8712/1341.49, bank-conflict 29224/5139.28 → 24637/4414.12,
and read/write 7769/1398.35 → 7148/1281.11. Multi-stream is mixed: 5072/751.03
→ 4855/793.87, so lower completion time does not imply lower mean latency in every
case. Peak simulator RSS was 20,048 KiB; no new dependencies or datasets were used.

This report records only measurements actually run in the repository. The WSL2
Release build completed with GCC 13.3 using Ninja and `--parallel 2`. The targeted
controller validation passed 217 tests, including adaptive integration and
scalar-stat assertions.

The remaining evaluation is reproducible with the existing Python harness and
should report simulated cycles separately from host wall time. Required workload
families are sequential, random, row-local, bank-conflict, mixed read/write, and
multi-stream contention; each must use identical traces, DRAM configuration, and
seed for baseline/adaptive comparisons.

Current measured evidence: 217 controller-scheduling tests passed; pytest peak
RSS was 59,508 kB, wall time 1.48 s, controller source tree 8,208 lines, and
Release build output 13,462,051 bytes. No performance improvement is claimed
without the baseline/adaptive workload matrix.

## Deterministic comparison (200 requests, one repetition)

| Mode | Simulated cycles | Mean read latency | Max waiting | Row hits | Bank conflicts | Turnarounds | Host ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline FRFCFS/Open | 5608 | 862.26 | 4278 | 85 | 80 | 65 | 0.848 |
| Adaptive/AdaptiveRow | 5780 | 794.62 | 4069 | 85 | 77 | 69 | 0.935 |

This controlled run is the current v1.1.1 seed-1 reference.

The current v1.1.1 matrix contains 36 rows (six workloads × three seeds × two
modes), validated by `tools/regression_guard.py`. Seed-1 mean read latency,
baseline → adaptive, is: sequential 862.26 → 794.62; random 1421.52 → 1249.26;
bank-conflict 4773.00 → 3283.00; read/write 1255.71 → 976.85; and multi-stream
696.16 → 704.56. Multi-stream is a documented regression; these are small
deterministic experiments, not a claim of general superiority.

The resource guard passed with a maximum benchmark-process RSS of 20,048 KiB
(well below the 512 MiB limit); all 7,200 submitted benchmark requests were
accounted for as served, forwarded, or coalesced completions.
