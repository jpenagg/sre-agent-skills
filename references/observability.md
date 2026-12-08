# Observability & Alerting Reference

Load only when Prometheus/Alertmanager, CloudWatch, or multi-backend metrics/alerts are in scope. Confirm metric names by querying and getting data back; listing endpoints are often incomplete.

## Prometheus & Alertmanager (`alert-audit`, `oncall-handoff`)

```bash
# Alert rules, routing tree, route test, and active silences
curl -s "$PROM_URL/api/v1/rules?type=alert" | jq '.data.groups[].rules[] | {name, query, duration, labels, health}'
amtool --alertmanager.url="$AM_URL" config routes show
amtool --alertmanager.url="$AM_URL" config routes test <label>=<value>
amtool --alertmanager.url="$AM_URL" silence query
```

```promql
# Firing time per alert (samples × evaluation interval; verify against a known recent alert)
sum by (alertname) (count_over_time(ALERTS{alertstate="firing"}[30d]))

# Episodes per alert (set step to the rule group's evaluation interval)
sum by (alertname) (sum_over_time((ALERTS{alertstate="firing"} unless ALERTS{alertstate="firing"} offset 1m)[30d:1m]))
```

## Universal Metrics & Logs Query Traps (`investigate`, `right-size`, `alert-audit`)

- **Discovery lies:** metric-listing endpoints can omit series. Confirm existence by querying; discover label values by grouping.
- **Counters vs. rates:** cumulative counters require rate/per-second conversion (`rate()`, `per_second()`, `.as_rate()`); raw counters look like runaway spikes.
- **Cumulative gauges:** per-instance running totals drift with instance age and churn; compare deltas or baseline.
- **Duplicate series:** inspect deduplication labels before summing or taking max; distinguish duplicate scrapes from real shards/containers.
- **Rollout double-counting:** overlapping old/new replicas inflate instance counts; use hourly minimums or medians for fleet size.
- **High-cardinality / disabled labels:** fall back to instance-name prefix filters and record the limitation.
- **Result caps:** if a log or event search hits the exact API limit, it is truncated—narrow the query or split the window.
- **Resolution and percentiles:** never average percentiles or treat a percentile of hourly averages as a raw-sample percentile. Use ≤ 5m resolution (or ≤ evaluation interval for alert backtesting).
- **Retention:** Kubernetes events, previous-container logs, CloudWatch alarm history, and deploy histories commonly have short retention; current state cannot establish past events.
