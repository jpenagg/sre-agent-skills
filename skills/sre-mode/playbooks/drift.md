### Drift Audit

**Posture:** Read-only, non-locking diffing. **Deliverable:** Prioritized drift inventory leading with revert hazards and destructive pending changes.

1. Confirm target account/cluster/workspace/app, deployed git ref, clean working tree status, and non-locking diff access.
2. Follow `../../drift/SKILL.md`: dispatch `sre-collector` lanes for IaC/state diff, GitOps/cluster diff, unmanaged resources, and audit logs + recent incidents.
3. Filter expected controller noise (with counts) without hiding security, capacity, or reliability attributes.
4. Trace origin for every substantive diff (**Drift Is Often a Live Fix**) and highlight revert hazards and destructive replacements (`-/+`) at the top.
5. For high-risk workspaces, run **interrogate** (`../../interrogate/SKILL.md`) on any `Reconcile live to IaC` recommendation to confirm it will not revert an undocumented fix.
6. Return the prioritized inventory and safe reconciliation sequence.

**Next stage:** Route backports or cleanup PRs to **infra-change** (always backporting revert hazards before any apply).
