### On-Call Handoff

**Posture:** Read-only and draft-only (stays local). **Deliverable:** 3–5 minute skimmable shift brief leading with active landmines.

1. Confirm team/rotation, environment(s), shift window (default last 7 days UTC), rotation timezone, and previous handoff.
2. Follow `../../oncall-handoff/SKILL.md`: dispatch `sre-collector` lanes for live health, silences/overrides, incidents/chat, paging load, deploys/maintenance, and open tickets.
3. Reconcile chat claims ("mitigated", "silence removed", "auto-sync back on") against live state (**Verify Live State**) and flag items persisting ≥ 2 shifts.
4. Assign incoming postures (`Watch / act now`, `If it pages`, `Follow up`, `FYI`) and return the local `DRAFT` with explicit gaps.

**Next stage:** Point chronic noise to **alert-audit** and unresolved incidents to **investigate** or **postmortem**.
