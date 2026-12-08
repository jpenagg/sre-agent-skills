---
name: postmortem
description: >
  Drafts a blameless incident postmortem from the evidence that already exists: an
  investigation report, the incident channel or ticket, paging history, alerts, deploy
  history, and metrics. Tool- and platform-agnostic: uses whatever is available (any CLI or
  MCP server: Slack/Teams, PagerDuty/Opsgenie/incident.io, Jira/Linear/GitHub Issues,
  Datadog, Prometheus/Grafana, CloudWatch, Argo CD/Flux/Helm, git). Rebuilds the timeline
  from data, checks the team's narrative against it, measures impact and time to detect and
  mitigate, separates trigger from contributing factors, and proposes specific action items
  tied to evidence. Use for "write the postmortem for yesterday's checkout outage", "draft an
  incident review from this channel", "turn this investigation into a postmortem", "RCA doc
  for INC-123". Read-only; the draft stays local for human review.
compatibility: Requires an agent with read access to the incident record through files, APIs, CLIs, or connectors. Local draft writing is optional. No specific incident tool, chat platform, shell, MCP server, or subagent support is required.
---

# Postmortem

Turn an incident's evidence into a blameless written review. Do not fix things, file tickets, or publish anything. Every statement is backed by retrieved data or labeled `Reported` from a person, plus the open questions only responders can answer.

A postmortem is not a second investigation: start from any existing investigation report or `evidence-log`. If the cause was never established, say so and recommend `../investigate/SKILL.md` rather than writing a tidy story.

Follow `../sre-mode/SKILL.md` (especially **Claims Are Not Evidence**, **Empty Is Not Clean**, **Separate Mechanism From Payload**, and **Encode Guardrails in Structure**). Expect rolled-up metrics, expired events, and trimmed deploy history when drafting days later; record actual resolution and retention.

## Skill-Specific Rules

1. **Read-only and draft-only.** Never post to chat, create/edit tickets, update incident tools/wikis/status pages, commit drafts, or open PRs unless explicitly asked.
2. **Blameless and role-based.** Describe what the system allowed and what people could see. Refer to people by role ("on-call", "a responder", "the change author"), never by name. Treat "human error" as a starting point, never a cause. No "should have", "failed to", "careless", or "obvious".
3. **Label every row and causal claim:** **Verified** (retrieved primary data), **Reported** (stated by a person/tool, unchecked), or **Inferred** (reasoning from verified facts).
4. **Never invent impact or revenue.** Write `unknown` and what would provide it when missing.
5. **Security incidents pause first.** If the incident involves a suspected breach, leaked credential, or data exposure, stop and ask how it should be handled before drafting.
6. **UTC everywhere**, with the user's timezone in parentheses for key moments when known.

## Step 0 — Discover Toolbox and Inputs

Reuse session discovery or `sre-stack` if loaded; otherwise check available MCPs, exports, and CLIs (without installing):

```bash
for c in gh glab jq git pd kubectl oc helm argocd flux aws gcloud az pup logcli \
         promtool sentry-cli; do
  command -v "$c" >/dev/null && echo "have: $c"
done
```

Map capabilities across: **Investigation report / evidence-log**, **Human context** (Slack/Teams, call notes, tickets), **Incident tool / paging**, **Metrics / logs / traces**, **Deploys / config**, **Past postmortems** (`docs/postmortems/`, wiki), and **Issue tracker**. State what any missing category costs (e.g., no metrics means impact and recovery remain `Reported`).

## Step 1 — Establish the Incident Record

Resolve **one** incident and state it in one short block:
- **Incident:** ID, channel, ticket, or investigation report (ask if missing; never guess "the most recent").
- **Status:** incident tool state + current live symptom. **If impact is ongoing, stop**—offer a status summary instead; a postmortem is premature.
- **Severity:** as declared by the team (or `not declared`; never assign one).
- **Affected services & environment:** verified scope (never default to production).
- **Window:** earliest symptom in data − 30m to recovery + 30m (derived from the alert query, not declared times).
- **Template:** conform to the org's existing template if found, appending any missing Step 6 sections rather than dropping content.

Reuse verified rows and gaps from any prior investigation report or `evidence-log`. When reading an incident channel/ticket: search including archived channels, read **oldest-first**, follow threads/cross-links one level deep, and harvest links, milestones, actions taken (with role and time), decisions and their inputs, dropped theories, and access/tooling friction.

## Step 2 — Build the Timeline From Two Sources

Collect the **system record** and **human record** in parallel via `sre-collector` (using `../sre-mode/worker-contract.md` kickoff; sequentially if delegation is unavailable), then merge them. Disagreements between the two are findings.

### Key Times

| Milestone | Preferred source | Trap |
|---|---|---|
| Triggering change/event | Deploy/sync event, flag audit log, cloud event, traffic/dependency metric | Merge time ≠ deploy time; pair commits with rollout events |
| Impact start | Alert query or user-facing SLI crossing baseline | Not alert trigger time (`for:` and eval windows lag) |
| Detected | First alert trigger, or first human report if earlier | Human/customer report before first page is a detection gap |
| Acknowledged | Paging tool log | Auto-ack and escalation look alike; read log entries |
| Declared | Incident tool or channel creation | Channel creation can precede or follow declaration |
| Mitigating action | Deploy tool, cloud audit log, orchestration events | Chat "rolled back" time is when typed, not when effective |
| Impact end | Same query returning to baseline and staying there | Not when marked resolved |
| Resolved (declared) | Incident tool | Often minutes to hours after impact ended |

Compute: **time to detect** (impact start → detected), **time to acknowledge**, **time to mitigate** (detected → impact end), and **total impact duration**. Mark intervals approximate if built on `Reported` times.

**Timeline traps:** message time ≠ event time; confirm timezones on exports/screenshots; record every episode and quiet stretch for flapping/reopened incidents; report time ranges for rolled-up metrics; note expired short-retention sources as gaps; log decisions alongside what responders could see at the time.

## Step 3 — Check the Narrative

Test the team's settled story against primary data:
1. **Did the mitigation end the impact?** Recovery starting before or long after the action implies another cause; remember rollbacks also restart processes and flush caches.
2. **Does the trigger precede impact in every episode?** Check clean baseline windows too.
3. **Does the mechanism have evidence beyond timing?** Look for the predicted failure signal (pool saturation, OOM, error class, downstream latency).
4. **Surface what does not fit.** Never discard unexplained observations.

Assign cause level explicitly:
- **Established:** mechanism demonstrated; data shows each link from trigger to symptom and removing the trigger ended impact.
- **Probable:** timing and mechanism fit with no contradiction, but a link is undemonstrated (name the missing link).
- **Not established:** competing explanations remain or evidence is gone (list candidates and what distinguishes them; recommend `investigate` as action #1 rather than expanding scope).

## Step 4 — Measure Impact

Report what users experienced, marking each figure **measured**, **estimated** (with method), or **unknown**:
- **Duration:** impact start → impact end per episode.
- **Magnitude:** failed/degraded ÷ total requests from user-facing SLI (give percentage and peak, not "down").
- **Who was affected:** breakdown by endpoint, region, tenant tier, client type (`unknown` if no per-user field).
- **Hidden impact:** client retries, backlogs, delayed jobs, dropped events, stale data.
- **Data integrity:** "no data loss" requires a check that was actually run.
- **Error budget:** consumed against a **defined** SLO (never invent a target).
- **Support / external signal:** actual counts from support/status tools.

## Step 5 — Analyze and Check Prior Incidents

Sort verified facts (citing timeline rows) into **Trigger**, **Contributing factors** (absent/bypassed defenses), **Detection**, **Response**, and **Recovery**. Ask *"what made this possible?"* until the answer is a property of the system; stop before speculation and put intent questions under `Open questions`. Record what went well and where luck helped.

Blameless framing examples:
- *"The deploy proceeded with a pending migration; nothing in the pipeline checks for one"* (not *"forgot to run the migration"*).
- *"The review showed the template change; the rendered config was not part of the diff"* (not *"should have been caught in review"*).

**Prior incidents:** search past postmortems/incidents for the same service, alert, or factor and check whether earlier action items were completed. An open earlier action item that would have helped here is a contributing factor.

## Step 6 — Action Items and Draft

Every action item addresses a numbered contributing factor or detection/response gap:
- **Specific and checkable** ("done when..."), typed (**Prevent**, **Detect**, **Mitigate**, **Process**), preferring the **failure class** over the single instance (offer `../encode-guardrail/SKILL.md` for structural prevent/detect items).
- **Quantify savings only from data** (e.g., replay a proposed alert over the incident window and baseline before claiming an earlier detection time).
- **Suggest an owning team/role** (never a person), link existing tracker tickets instead of duplicating, rank concisely, and name the single highest-impact item. Drop vague prose ("be more careful", "improve monitoring").

For major incidents, run `../interrogate/SKILL.md` on the narrative and action items before finalizing. Return the draft in-session (or to a requested local path; never commit or publish):

```markdown
# Postmortem: <what happened, stated as system behavior> — DRAFT
<incident ID · severity as declared · date (UTC) · status: agent-drafted, not yet reviewed>

## Summary
<3–5 sentences: user experience and duration, trigger, what ended it, cause level>

## Impact
| Measure | Value | Basis (measured / estimated / unknown) |
|---|---|---|

## Key times (UTC)
| Milestone | Time | Source | Status |
|---|---|---|---|
Time to detect · time to acknowledge · time to mitigate · total impact duration

## Timeline (UTC)
| Time | Source | Event | Status |
|---|---|---|---|

## What happened
<trigger → mechanism → impact → recovery. Cause: Established / Probable / Not established,
 missing link or competing candidates, what does not fit>

## Contributing factors
1. <condition> — evidence: <timeline rows>

## Detection and response
<how found, what helped, what slowed diagnosis or mitigation>

## What went well / where we got lucky

## Action items
| # | Action | Type | Addresses | Done when | Suggested owner | Priority | Existing ticket |
|---|---|---|---|---|---|---|---|

## Prior incidents
<matches and state of their action items, or "none found" / "not searched">

## Open questions for review
<decisions, what was on screen, Reported statements needing confirmation>

## Not verified / gaps
<missing tools, auth, retention, rolled-up/truncated data, claims left Reported>
```

Write an **external/customer-facing summary** only if asked, as a separate section containing only `Verified` facts with no internal hostnames, people, or vendor attribution. Keep `DRAFT` until a human removes it, and tell the user which sections need responder review most.
