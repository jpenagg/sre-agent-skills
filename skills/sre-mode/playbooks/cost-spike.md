### Cost Spike

**Posture:** Read-only. **Deliverable:** Spend/usage drivers ranked by active $/day burn, correlated change/event, and safe mitigation steps.

1. Confirm target account/project/observability org, anomaly dates vs. clean baseline (UTC), and billing lag.
2. Follow `../../cost-spike/SKILL.md`: dispatch `sre-collector` lanes across billing breakdown (service → usage type → resource/tag), live usage telemetry, and recent deploys/incidents/audit logs.
3. Separate accounting/credit expiry from real usage jumps and check high-velocity culprits (NAT/cross-AZ transfer, log/metric cardinality, retry loops, orphaned storage, leftover incident scale-ups).
4. Verify no candidate cleanup resource is an active incident mitigation or DR copy (**Drift Is Often a Live Fix**).
5. Return drivers ranked by active daily burn with stop-the-bleeding steps and structural prevention handoffs.

**Next stage:** Route approved fixes to **infra-change**, prevention policies/budgets to **encode-guardrail**, and 30-day fleet optimization to **right-size**.
