### Migration

**Posture:** Planning and local IaC authoring first; pause for explicit approval before every live cutover step. **Deliverable:** Staged migration runbook with entry gates, verification queries, and rollback criteria at every boundary.

1. Frame the migration (current → target state), criticality tier, downtime/SLO budget, data consistency requirements, and falsifiable done check. Start an **evidence-log**.
2. Ground against live state and IaC: inventory affected resources, callers, dependencies, quotas, and existing drift (**Verify Live State**, **Drift Is Often a Live Fix**).
3. Break into independently verifiable phases ordered riskiest-unknown-first (expand → dual-run/shadow → canary/cutover → soak → contract/cleanup) with entry checks, live verification signals, and exact rollback triggers/commands per phase.
4. Run **blast-radius** (`../../blast-radius/SKILL.md`) on every stateful or one-way phase (DDL, DNS/LB cutovers, DB/cluster upgrades, IAM trust changes).
5. Run **interrogate** (`../../interrogate/SKILL.md`) on the migration plan to break rollback assumptions, connection draining, version skew, or quota limits.
6. Present the phased plan for human sign-off before authoring phase-1 PRs (via **infra-change**) or executing live steps.

**Output:** phased migration runbook, verification queries, rollback procedures, `blast-radius` proofs, `interrogate` findings resolved, and **evidence-log** path.
