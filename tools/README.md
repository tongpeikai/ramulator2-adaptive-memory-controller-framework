# Reproducible benchmark entry point

The controller-scheduling pytest harness is the small deterministic smoke
benchmark. Run it after building with:

```sh
PYTHONPATH=python pytest -q tests/controller_scheduling/test_adaptive_controller.py
PYTHONPATH=python:. python3 tools/run_adaptive_benchmark.py benchmark_results
PYTHONPATH=python:. python3 tools/regression_guard.py benchmark_results/baseline_adaptive.json
# Optional limits: JSON, max-wait cycles, max-sim cycles, max RSS KiB
PYTHONPATH=python:. python3 tools/regression_guard.py benchmark_results/baseline_adaptive.json 100000 1000000 524288
```

Large trace downloads and full-system workloads are deliberately excluded.
