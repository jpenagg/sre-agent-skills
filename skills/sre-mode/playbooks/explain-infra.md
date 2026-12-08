### Explain Infra

**Posture:** Read-only. **Deliverable:** Verified Mermaid topology diagram, hop-by-hop table grounded in IaC + live state, and record-backed design rationale.

1. Confirm target subsystem/request path, environment, and whether the user wants `how`, `why`, or both.
2. Follow `../../explain-infra/SKILL.md`: dispatch `sre-collector` lanes across IaC/GitOps config, live routing/cloud/cluster state, and git/PR/ADR/postmortem history.
3. Cite exact `file:line` and live objects per hop (marking uninspected hops `[Unverified]`), separate record-backed rationale from inference, and flag any IaC vs. live drift spotted.
4. Return the diagram, hop-by-hop table, `Why` summary, gotchas, and gaps.

**Next stage:** Route spotted live divergence to **drift** or reliability gaps to **prr**.
