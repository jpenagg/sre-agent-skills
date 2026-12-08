---
name: status-update
description: >
  Drafts a concise, jargon-free incident or operational status update for internal
  stakeholders, executives, or external status pages from verified investigation data,
  evidence logs, or incident channels. Strips speculation, internal hostnames, and blame;
  leads with user impact, current state, next checkpoint, and any decisions waiting on
  leadership. Read-only and draft-only: never posts or publishes. Use for /status-update,
  "draft an exec update for this incident", "write a status page update", or "summarize this
  incident for stakeholders".
compatibility: Requires an agent with read access to the current session, evidence log, incident channel, or telemetry through files, APIs, CLIs, or connectors. No external publishing tools are required.
---

# Status Update (Incident & Stakeholder Brief)

Turn messy active-incident data or an `evidence-log` into a crisp, plain-English update calibrated to its audience. **Draft-only:** return locally for human review—never post to Slack/Teams, email, or update a status page.

Follow `../sre-mode/SKILL.md` (especially **Claims Are Not Evidence**, **Verify Live State**, and **Empty Is Not Clean**).

## Skill-Specific Rules

1. **Verified facts only in external/status-page drafts.** Never publish `Inferred` causes, unverified ETAs, internal hostnames, cluster/account IDs, vendor blame, employee names, or raw error logs in a customer-facing update.
2. **No jargon, no filler, no false certainty.** Lead with what users experience right now, whether it is getting better or worse, what the team is doing, and when the next update is due. Never write "fixed" unless live telemetry confirms recovery (**Verify Live State**); use `Mitigating` or `Monitoring recovery` while metrics settle.
3. **Surface decisions clearly.** If leadership or another team must make a call (e.g., disable a feature, fail over regions, notify affected customers), make each call decidable from the brief alone (options, tradeoff, recommendation, deadline).
4. **Security incidents pause first.** If the event involves a suspected breach, data exposure, or leaked credential, stop and confirm legal/security approval before drafting external wording.
5. **Include UTC plus audience timezone** when known.

## Step 1 — Confirm Audience & Freshness

Resolve from the prompt (ask only if unclear):
- **Audience:** `internal-stakeholder` (default — engineering/product/support), `executive` (business impact + risk + decisions), or `external` (status page / customer-safe).
- **Source freshness:** check the latest primary metric/status timestamp vs. now (UTC). If live metrics were not re-checked recently, flag the staleness to the operator before they send it.

## Step 2 — Extract Only What Matters

Pull from the active session, `evidence-log`, incident channel, or live metrics:
- **Current status:** `Investigating` | `Identified` | `Mitigating` | `Monitoring` | `Resolved`.
- **User/business impact:** who is affected, what fails or is slow, quantified from measured SLIs (or explicitly marked `impact scope still being measured`—never guess percentages or revenue).
- **Start time (UTC)** and **current trajectory** (stable, worsening, recovering).
- **Active actions:** what concrete mitigation is underway right now (plain language, no internal pod/commit soup).
- **Next update time (UTC)** (e.g., `+30m` for active P1).
- **Decisions needed** (internal/exec only).

## Step 3 — Draft the Update

### Internal Stakeholder / Executive Format

```markdown
# Status Update (<Audience>) — DRAFT
**Status:** <Investigating | Identified | Mitigating | Monitoring | Resolved> · **As of:** <YYYY-MM-DD HH:MM UTC (TZ)>

**User impact:** <1–2 plain sentences with measured scope and start time UTC; state if partial vs. full>
**Current state:** <improving / stable / worsening — backed by latest verified signal + timestamp>
**What we're doing now:** <1–2 concrete actions underway, no jargon>
**What we know vs. don't know yet:** <1 line Verified cause/trigger, or "Root cause still under investigation">
**Decisions / help needed:** <decidable options + recommendation, or "None right now">
**Next update:** <YYYY-MM-DD HH:MM UTC (TZ)>
```

### External / Status-Page Format *(only when requested)*

```markdown
# External Status Update — DRAFT (review before publishing)
**Status:** <Investigating | Identified | Monitoring | Resolved> · **Posted:** <YYYY-MM-DD HH:MM UTC>

<2–4 plain sentences: affected customer capability, start time UTC, current state ("we have applied a change and are monitoring recovery" / "we are actively investigating"), any safe customer workaround, and when the next update will follow. Zero internal hostnames, names, unverified causes, or speculative ETAs.>
```

End with a 1–2 line **Operator check before sending** noting any unverified claims stripped out or live checks still pending.
