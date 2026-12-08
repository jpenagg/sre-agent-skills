### Right-Size

**Posture:** Read-only. **Deliverable:** Per-resource capacity verdicts with verified specs, pricing deltas, coupled constraints, and IaC paths.

1. Confirm scope, resource kinds, and lookback (default 30 days, minimum 14). Stop and report if no historical utilization source exists.
2. Follow `../../right-size/SKILL.md`: inventory and group fleets (ASGs, nodegroups, replica sets), then dispatch `sre-collector` lanes per kind for raw p95/p99/max metrics and native recommender opinions.
3. Classify on peaks and binding dimensions (**Peaks and Constraints Over Averages**); mark missing binding dimensions (such as unmeasured VM memory) as `insufficient data`.
4. Verify candidate specs, AZ/orderability availability, prices, commitments (RI/SP/CUD), HA/failover load, and size-coupled limits (**Backtest Before Proposing Numbers**).
5. Return recommendations ranked by reliability risk first (under-provisioned), then safe savings, with explicit gaps.

**Next stage:** Implement approved sizing edits via **infra-change**.
