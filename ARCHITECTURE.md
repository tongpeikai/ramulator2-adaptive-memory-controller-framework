# Adaptive Controller Framework

The framework is integrated at Ramulator2's existing `ControllerBase` seams.
`scheduler: Adaptive` scores only requests that pass the controller's prerequisite,
refresh, active-bank, and DRAM timing predicates. Its score combines bounded EWMA
queue pressure, row-buffer locality, request age, and a stable bank term; age is
monotonic and bounded to preserve forward progress. Requests older than
`starvation_threshold` receive a bounded dominant priority boost.

`row_policy: AdaptiveRow` makes opportunistic close decisions only after checking the
actual command timing. Adaptive scheduling weights are relative to queue pressure and
observed row locality; bank selection uses bounded occupancy/service/conflict pressure.
`adaptive_drain` adds bounded hysteresis and a maximum write
drain interval to the shared `set_write_mode()` path, so GenericDDR, LPDDR, HBM,
PUM, and security controllers retain their protocol-specific issue logic.

The shared controller records bounded scalar telemetry for queue latency, maximum
waiting time, row conflicts, and read/write turnarounds. No unbounded event log is
created. Existing scheduler, row policy, refresh, callback, and address-mapping
interfaces remain unchanged; selecting the original implementations preserves the
baseline path.

`tools/regression_guard.py` validates non-negative metrics, paired
baseline/adaptive coverage, maximum waiting time, simulated-cycle bounds, and
host-runtime bounds.

## Configuration

```yaml
scheduler:
  impl: Adaptive
  ewma_alpha: 0.125
  age_weight: 1.0
  locality_weight: 8.0
  bank_balance_weight: 2.0
row_policy:
  impl: AdaptiveRow
adaptive_drain: true
max_write_drain_cycles: 256
```
