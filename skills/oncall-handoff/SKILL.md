---
name: oncall-handoff
description: >
  Drafts a verified on-call shift handoff or weekly operational review brief from live system
  state, paging history, incident channels, active silences and workarounds, recent and
  upcoming deploys or maintenance, and open follow-ups. Surfaces landmines carrying into the
  next shift first (active degradations, expiring silences, temporary overrides, paused GitOps,
  unbaked deploys, imminent maintenance), verifies chat claims against live state, and keeps
  the brief concise and blameless. Tool- and platform-agnostic: uses whatever is available
  (PagerDuty/Opsgenie/incident.io, Slack/Teams, Datadog/Prometheus/Alertmanager/Grafana/
  CloudWatch, kubectl/Argo CD/Flux, aws/gcloud/az, Jira/Linear/GitHub Issues). Use for
  "write my on-call handoff", "summarize this week's on-call shift", "prepare shift handover
  for payments", "what does the next on-call need to know". Read-only; draft stays local for
  human review.
compatibility: Requires an agent with read access to paging, incident, monitoring, or chat records through files, APIs, CLIs, or connectors. Local draft writing is optional. No specific paging tool, chat platform, monitoring backend, shell, MCP server, or subagent support is required.
---

# On-Call Handoff

Produce a concise, verified shift handoff draft so the incoming on-call responder knows what is broken right now, what temporary workarounds or silences remain active, what happened during the outgoing shift, and what is likely to page next. Stay strictly read-only and draft-only (never post, email, ack pages, or edit silences/tickets).

For deep single-incident analysis use `../investigate/SKILL.md` or `../postmortem/SKILL.md`; for 30-day alert tuning use `../alert-audit/SKILL.md`. Follow `../sre-mode/SKILL.md` (especially **Verify Live State**, **Empty Is Not Clean**, and **Claims Are Not Evidence**). Load `../../references/kubernetes.md`, `../../references/aws.md`, and `../../references/observability.md` only for detected tools.

## Skill-Specific Rules

1. **Surface landmines first.** Active degradations, unremoved workarounds, expiring silences, paused automation, unbaked deploys, and imminent maintenance go at the top—never buried in chronology.
2. **Verify current state live.** Re-check every chat claim ("mitigated", "silence removed", "auto-sync back on") against live tools. Label unchecked chat claims `Reported (unverified live)`.
3. **Blameless and role-based.** Report load by rotation or team; never rank individuals by ack time. Name individuals only if asked for escalation contacts.
4. **Restricted security incidents:** reference only the ID or `"restricted security incident—details omitted"` and ask before summarizing.
5. **UTC everywhere**, with rotation timezone in parentheses when known. Compute off-hours counts only when rotation timezone is known; otherwise report by UTC hour and state off-hours was not computed.
6. **Follow existing team templates** when present, appending any critical landmine sections below they lack.

## Step 0 — Discover Toolbox

Reuse session discovery or `sre-stack` if loaded; otherwise inspect MCPs, exports, and CLIs (without installing):

```bash
for c in pd amtool promtool pup datadog-ci kubectl oc argocd flux \
         aws gcloud az gh glab jq; do
  command -v "$c" >/dev/null && echo "HAVE $c"
done
```

Confirm live identity/context before querying and summarize available vs. missing capabilities across: **Paging & schedules**, **Incident tool & chat**, **Monitoring & silences**, **Runtime & GitOps**, **Cloud health & certs**, and **Issue tracker & docs**. Note what each gap costs.

## Step 1 — Establish Shift Scope

Resolve and state in one short block:
- **Team / rotation / services:** prompt, schedule, escalation policy, or service tags (ask if missing; never pull every team's pages).
- **Environment(s):** verified targets (never default to production unconfirmed).
- **Shift window (UTC):** ending rotation interval, or default **last 7 days up to now (UTC)**.
- **Rotation timezone:** schedule metadata or prompt (never infer from agent host).
- **Previous handoff:** last shift's handoff note (or `not found`, limiting carryover tracking).

## Step 2 — Collect the Six Handoff Pillars

Fan out independent read-only lanes via `sre-collector` (with `../sre-mode/worker-contract.md` kickoff; sequentially if unavailable): paging & schedules, live alerts/silences/workload health, incident channels & previous handoff, deploys/GitOps/cloud maintenance, and issue tracker.

### 2a. Live health right now
Currently firing alerts, open/acked paging incidents, active SLO burn or exhausted error budgets, and unhealthy workloads (CrashLoop/Pending pods, degraded deploys, stuck rollouts).

### 2b. Active silences, overrides, and landmines
- **Active silences, downtimes, disabled alerts:** creator role, reason, exact expiry (UTC); flag expiries during the incoming shift (especially overnight) or missing expiry/reason.
- **Paused/overridden automation:** Argo CD auto-sync off or `OutOfSync`, Flux `SUSPENDED=True`, frozen CI pipelines, pinned versions or active rollbacks not yet rolled forward.
- **Temporary mitigations:** cross-check incident channels/tickets for flipped feature flags, manual scaling, AZ/region traffic drains, temporary rate limits/WAF rules, or bypassed checks—and verify live whether each is still active.
- **Imminent expiries & maintenance (next 7–14 days):** RDS/cloud pending maintenance, provider health events, expiring TLS certificates.

### 2c. Incidents and notable events during the shift
Declared incidents (ID, severity, UTC impact window, status `Open` / `Mitigated — monitoring` / `Resolved`, 1–2 sentence verified summary, postmortem link, incoming-shift actions) plus unpaged degradations or near-misses from ops/support channels.

### 2d. Paging load and recurring noise snapshot
Total pages, unique alerting rules, off-hours count (if timezone known), top 3–5 loudest alerts (count + actionable vs. self-resolved), and a one-line **"If it pages"** note with verified runbook link for each likely recurring alert. Point chronic noise to `alert-audit`.

### 2e. Recent deploys and upcoming changes
- **Unbaked recent changes (last 24–48h):** prod deploys, infra/config edits, or rollbacks not yet tested against peak traffic or weekly batch jobs.
- **Upcoming (next 7 days):** maintenance windows, upgrades, risky launches/migrations, expected traffic events with UTC times.

### 2f. Carryover items and continuity
Open investigations, pending PRs removing temporary workarounds, high-priority ops tickets. Compare against the previous handoff and flag any workaround, silence, or carryover persisting **≥ 2 shifts**.

## Step 3 — Cross-Check and Assign Posture

1. Reconcile every chat claim against live state; move discrepancies straight to **Watch first**.
2. Tag each carryover/workaround with one posture:
   - **Watch / act now:** active degradation, expiring silence, risky recent deploy, maintenance in < 48h.
   - **If it pages:** known recurring issue with quick-reference action and runbook link.
   - **Follow up:** working-hours attention this shift (remove workaround, finish postmortem/ticket).
   - **FYI:** resolved cleanly; context only.
3. Keep it skimmable in **3–5 minutes**—link to channels, tickets, and dashboards instead of pasting logs.

## Step 4 — Draft the Handoff

Return locally in-session (or to a requested local path; never post, email, or commit):

```markdown
# On-Call Handoff: <team / rotation> — DRAFT
<shift window UTC (local if known) · environment(s) · generated YYYY-MM-DD HH:MM UTC · status: agent-drafted, review before sharing>

## Status at handoff
<Healthy | Watching | Degraded | Active incident> — <1–3 sentences backed by live checks right now>

## Incoming on-call: watch first
<active issues, unremoved workarounds, silences expiring this shift, paused automation,
 unbaked deploys (24–48h), maintenance (< 48h). If none verified, state what was checked>

## Active silences, overrides, and workarounds
| Item | Scope | Why it exists | Expires / review by (UTC) | Live state | Posture | Ticket / link |
|---|---|---|---|---|---|---|

## Incidents this shift
| ID | Sev | Impact window (UTC) | Status | Summary | Postmortem / follow-ups |
|---|---|---|---|---|---|

## Paging load snapshot
- **Pages:** <N total> (<M off-hours in TZ>, or "off-hours not computed") across <K unique alerts>
- **Top noisy alerts:** <alert (count, self-resolved share)> — <recommend `alert-audit` if chronic>
- **If it pages (known recurring):**
  - `<alert>`: <one-line verified check/mitigation + runbook link>

## Recent deploys and upcoming changes
- **Recent (last 24–48h / rollbacks):** <service, version/PR, time UTC, notes>
- **Upcoming (next 7d):** <maintenance windows, upgrades, launches/migrations with UTC times>

## Carryover items
| Item | Posture | Context / next step | Ticket | Shifts carried |
|---|---|---|---|---|

## Questions for outgoing on-call before sharing
<verbal escalations, undocumented workarounds, why a silence exists, what still feels fragile>

## Not checked / gaps
<unavailable tools, auth errors, live state unverified, unknown rotation TZ, missing prior handoff>
```

Keep `DRAFT` until the outgoing responder reviews and removes it.
