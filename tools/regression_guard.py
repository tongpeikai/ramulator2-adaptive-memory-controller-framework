"""Machine-readable bounded regression guard for benchmark outputs."""
import json, sys
from pathlib import Path

data = json.loads(Path(sys.argv[1] if len(sys.argv) > 1 else "benchmark_results/baseline_adaptive.json").read_text())
max_wait = int(sys.argv[2]) if len(sys.argv) > 2 else 100000
max_cycles = int(sys.argv[3]) if len(sys.argv) > 3 else 1000000
max_rss_kb = int(sys.argv[4]) if len(sys.argv) > 4 else 512 * 1024
assert len(data) >= 36, f"expected 36 baseline/adaptive rows, got {len(data)}"
groups = {}
for row in data:
    for key in ("sim_cycles", "avg_read_latency", "p50_read_latency", "p95_read_latency", "p99_read_latency", "max_waiting_time", "row_hits", "bank_conflicts", "turnarounds"):
        assert row[key] >= 0, (row["workload"], row["seed"], key)
    assert row["served"] == row["submitted"], (row["workload"], row["seed"], row["served"], row["submitted"])
    assert row["max_waiting_time"] <= max_wait
    assert row["sim_cycles"] <= max_cycles
    assert row["wall_ms"] < 60000
    assert row["peak_rss_kb"] <= max_rss_kb, (row["workload"], row["seed"], row["peak_rss_kb"])
    groups.setdefault((row["workload"], row["seed"]), set()).add(row["mode"])
assert len(groups) == 18 and all(m == {"baseline", "adaptive"} for m in groups.values())
print(f"PASS regression guard: {len(data)} rows, {len(groups)} paired cases")
