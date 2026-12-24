"""Small deterministic baseline/adaptive comparison; no external traces."""
import csv, json, sys, time, resource
from pathlib import Path
import ramulator
from tests.controller_scheduling.harness import ControllerUnderTest

def run(adaptive: bool, seed: int = 1, workload: str = "mixed"):
    print(f"running {workload} seed={seed} mode={'adaptive' if adaptive else 'baseline'}", file=sys.stderr)
    dram = ramulator.dram.DDR5(org_preset="DDR5_16Gb_x8", timing_preset="DDR5_6400AN")
    scheduler = ramulator.scheduler.Adaptive() if adaptive else ramulator.scheduler.FRFCFS()
    policy = ramulator.row_policy.AdaptiveRow() if adaptive else ramulator.row_policy.Open()
    dut = ControllerUnderTest.make_generic_ddr(dram, scheduler=scheduler, row_policy=policy,
                                                adaptive_drain=adaptive, max_write_drain_cycles=64,
                                                num_cores=2)
    for i in range(200):
        n = i + seed * 3
        if workload == "sequential": row, bank = n // 16, (n // 4) % 4
        elif workload == "random": row, bank = (n * 37 + 11) % 128, (n * 19 + 3) % 4
        elif workload == "row_local": row, bank = (n // 16) % 8, n % 2
        elif workload == "bank_conflict": row, bank = n % 64, 0
        elif workload == "read_write": row, bank = (n * 7) % 64, n % 4
        elif workload == "multi_stream": row, bank = ((n % 4) * 29 + n // 32) % 128, (n % 4)
        else: row, bank = (n // 8) % 16 if n % 3 else (n * 17) % 128, n % 4
        while True:
            try:
                dut.send_request("Write" if i % 5 == 0 else "Read",
                                 dut.addr_vec(Rank=0, BankGroup=0, Bank=bank, Row=row, Column=(i % 16) * 8),
                                 source_id=i % 2)
                break
            except RuntimeError:
                dut.tick()
        dut.tick()
    t0 = time.perf_counter()
    dut.run_until_idle(max_ticks=100000)
    wall_ms = (time.perf_counter() - t0) * 1000
    stats = dut.stats()
    return {"mode": "adaptive" if adaptive else "baseline", "workload": workload, "seed": seed,
            "sim_cycles": stats["cycles"],
            "avg_read_latency": stats["avg_read_latency"], "max_waiting_time": stats["max_waiting_time"],
            "p50_read_latency": stats["p50_read_latency"], "p95_read_latency": stats["p95_read_latency"],
            "p99_read_latency": stats["p99_read_latency"],
            "row_hits": stats["row_hits"], "bank_conflicts": stats["bank_conflicts"],
            "turnarounds": stats["read_write_turnarounds"],
            "served": stats["num_read_reqs_served"] + stats["num_write_reqs_served"] + stats["num_write_reqs_coalesced"],
            "submitted": stats["num_read_reqs"] + stats["num_write_reqs"],
            "peak_rss_kb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            "wall_ms": wall_ms}

if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "benchmark_results")
    out.mkdir(parents=True, exist_ok=True)
    workloads = ["sequential", "random", "row_local", "bank_conflict", "read_write", "multi_stream"]
    rows = [run(adaptive, seed, workload) for workload in workloads for seed in (1, 2, 3) for adaptive in (False, True)]
    with (out / "baseline_adaptive.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    (out / "baseline_adaptive.json").write_text(json.dumps(rows, indent=2))
    print(json.dumps(rows, indent=2))
