### Runbook Verify

**Posture:** Strictly passive and read-only (never execute mutating runbook commands). **Deliverable:** Runbook defects ranked by 3am outage hazard plus paging alerts missing runbook links.

1. Confirm target service(s), runbook paths/wikis, and linked alert sources (prioritizing paging-alert runbooks).
2. Follow `../../runbook-verify/SKILL.md`: dispatch `sre-collector` lanes to cross-check runbook targets, metrics/dashboards, CLI flags, rollback paths, and ownership against live state and IaC.
3. Validate syntax, live targets, and GitOps conflicts passively (**Configured Is Not Tested**, **Verify Live State**).
4. Rank defects (`Broken / Dangerous` → `Stale / Misleading` → `Incomplete`) and list paging alerts with missing or dead runbook links.

**Next stage:** Route runbook PR fixes to **infra-change** and recurring rot checks to **encode-guardrail**.
