### Investigate

**Posture:** Read-only. **Deliverable:** UTC timeline, ranked evidence-cited hypotheses, and explicit gaps.

1. Confirm toolbox/auth (reuse session discovery or `sre-stack` rule) and resolve scope, UTC window, episodes, and a clean baseline.
2. Start an **evidence-log** (`../../evidence-log/SKILL.md`) for multi-episode or long investigations.
3. Follow `../../investigate/SKILL.md`: check known issues, map symptoms to signals, and dispatch independent read-only lanes to `sre-collector` (keeping inaccessible MCPs in the main thread).
4. Sanity-check lane returns against normal behavior and apply **Separate Mechanism From Payload** (check rollout mechanics before diffing commits).
5. For high-severity or contested causes, run **interrogate** (`../../interrogate/SKILL.md`) to challenge the leading hypothesis before reporting.
6. Deliver the UTC timeline, ranked hypotheses, refuted claims, and gaps.

**Next stage:** Chain to **postmortem** once impact ends, **status-update** for stakeholder comms, or **infra-change** for approved fixes.
