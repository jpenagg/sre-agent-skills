# Peaks and Constraints Over Averages

Averages hide outages. A database averaging 10% CPU that hits 90% during nightly batch jobs—or a burstable VM with depleted CPU credits—is not oversized.

- Measure **p95, p99, and max** at 5-minute resolution or finer; hourly rollups flatten spikes. Never average percentiles.
- Evaluate **every** coupled dimension before recommending a size or scaling target: CPU, memory working set, CPU credit balance, network bandwidth, storage IOPS/throughput, DB `max_connections`, and cache eviction headroom.
- Size to the **binding dimension** (the one closest to its limit) with explicit headroom (default ≥ 30% at p99) and check failover/DR load separately (a standby or DR replica must carry full load, not its idle traffic).
- If the binding dimension (commonly memory on VMs) is not measured, mark `insufficient data` rather than downsizing on CPU alone.
