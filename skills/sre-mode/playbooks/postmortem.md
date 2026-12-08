### Postmortem

**Posture:** Read-only and draft-only (stays local). **Deliverable:** Blameless review with verified impact, key times, contributing factors, and checkable action items.

1. Confirm the single resolved incident and check for an existing investigation report or **evidence-log** (stop if impact is still ongoing).
2. Follow `../../postmortem/SKILL.md`: collect system and human records in parallel via `sre-collector`, then merge and surface discrepancies.
3. Test the team's settled narrative against primary telemetry (**Claims Are Not Evidence**, **Separate Mechanism From Payload**) and assign cause level (`Established`, `Probable`, `Not established`).
4. Measure user impact, search prior incidents for uncompleted action items, and draft checkable action items tied to contributing factors.
5. For major incidents, run **interrogate** (`../../interrogate/SKILL.md`) on the narrative and action items to catch unsupported leaps or vague prose.
6. Return the local `DRAFT` and highlight sections requiring responder review.

**Next stage:** Route approved structural actions to **encode-guardrail** or **infra-change**.
