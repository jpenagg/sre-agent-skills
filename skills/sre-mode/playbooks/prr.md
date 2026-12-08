### Production Readiness Review (PRR)

**Posture:** Read-only. **Deliverable:** Domain scorecard, tier-calibrated findings with IaC/code paths, and readiness verdict.

1. Confirm service/change, trigger, environment(s), criticality tier, failure impact, and any org PRR template.
2. Follow `../../prr/SKILL.md`: dispatch `sre-collector` lanes across applicable domains (availability + scaling, dependencies + code, durability + deploy pipeline, observability + operability).
3. Verify compensating controls, reconcile IaC vs. live state (**Verify Live State**), and flag untested backups/failover (**Configured Is Not Tested**).
4. Calibrate severity to tier (**Calibrate to Blast Radius**) and assign `Ready`, `Ready with conditions`, `Not ready`, or `Insufficient evidence`.
5. For tier-1 launches, run **interrogate** (`../../interrogate/SKILL.md`) to challenge the verdict and hunt hidden single points of failure.
6. Return the scorecard, ranked findings, and explicit gaps.

**Next stage:** Route security depth to **harden**, drift checks to **drift**, and blocker fixes to **infra-change**.
