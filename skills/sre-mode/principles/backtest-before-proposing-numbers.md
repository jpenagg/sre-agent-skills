# Backtest Before Proposing Numbers

Never pull a threshold, window, or instance size out of habit or memory.

- **Alert changes:** replay the proposed expression and `for:` / multi-period duration against historical metrics over the lookback (at resolution no coarser than the alert's evaluation interval). Report `episodes now → proposed`, whether every real incident in the lookback is still caught, and the added detection delay.
- **Capacity sizing:** derive projected utilization explicitly from observed p99/max (`projected = observed × current_capacity / candidate_capacity`) using retrieved provider specs and prices. Verify non-linear limits (cache working set, connection limits, IOPS/network baselines) separately.
- **History floor:** require at least 14 days of representative history (default 30 days) so weekly cycles and batch jobs are visible. Less than 14 days → `insufficient data`.
- If historical replay or pricing data is unavailable, label the proposal **untested** or **price not retrieved**—never fabricate a saving or estimate.
