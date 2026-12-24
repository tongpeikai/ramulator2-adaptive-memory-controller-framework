# Contribution and Evidence Matrix

| Contribution | Runtime integration | Independent evidence | Status |
|---|---|---|---|
| Adaptive request scheduling | `scheduler/impl/frfcfs_adaptive.cpp`, `pick_best_ready_from()` | adaptive controller tests; 36-case benchmark | Implemented |
| Dynamic row-buffer policy | `rowpolicy/impl/adaptive.cpp`, `upgrade_by_row_policy()` | adaptive controller completion test | Implemented |
| Bank-aware scheduling | adaptive scheduler bank term; existing physical mapper unchanged | bank-conflict workload; row/bank counters | Implemented |
| Read/write drain control | `ControllerBase::set_write_mode()` | adaptive drain integration test | Implemented |
| QoS/starvation prevention | per-source fairness penalty and bounded age escalation | multi-source QoS test; per-source service stats | Implemented |
| Latency attribution | enqueue/service timestamps, timing waits, bounded percentile samples | P50/P95/P99 assertions and JSON output | Implemented |
| Runtime regression guards | `tools/regression_guard.py` | 36 paired rows, completion/RSS/cycle checks | Implemented |

## Verified limits

The current evidence includes 254 passing tests and 8 skipped upstream tests,
36 benchmark rows across six deterministic workload families and three seeds,
7,200 accounted-for benchmark requests, and a measured peak benchmark RSS of
20,168 KiB. Results are small-scope simulator experiments; they do not establish
general performance superiority. Timing-stall attribution is aggregated per
controller cycle rather than retained as an event trace, intentionally keeping
memory bounded.
