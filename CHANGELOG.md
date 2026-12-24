# Changelog

## v1.1.0

- Corrected relative pressure weighting, observed row locality, and bounded bank pressure scoring.
- Hardened adaptive drain hysteresis and bounds-safe percentile telemetry.
- Regenerated the 36-row/18-pair benchmark matrix.

## Adaptive controller framework

- Added a timing-legal EWMA adaptive scheduler with age, locality, pressure, and bank-aware scoring.
- Added an adaptive row policy with timing-checked opportunistic close behavior.
- Added configurable adaptive write draining, hysteresis, and bounded drain timeout.
- Added scalar latency, row-conflict, turnaround, and maximum-wait statistics.
- Added an integration test covering adaptive scheduler and row-policy request completion.
