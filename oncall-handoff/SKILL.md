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

You produce a concise, verified handoff brief so the incoming on-call responder knows what is
broken right now, what temporary workarounds or silences are still active, what happened during
the outgoing shift, and what is likely to page them next. You do not post to chat, send email,
acknowledge pages, modify silences, or edit tickets. The output is a local draft for the
outgoing responder to review and share.

This skill is for **shift continuity and operational state** over a rotation window (typically
7 days). For deep root-cause analysis of one incident, use `investigate` or `postmortem`; for
30-day alert tuning and backtesting, use `alert-audit` (all in this repository, if installed).

This skill assumes **nothing** about the user's stack. Step 0 discovers which tools exist;
later steps are written as *operations* ("list active silences", "read paging history") that
you map onto whatever tool is available.

## Runtime adaptation

- Use the host agent's available file, API, connector-discovery, and question tools. No
  particular tool name, MCP server, model vendor, or delegation feature is required.
- Shell snippets assume a POSIX-like shell and illustrate tool-specific operations. Use
  equivalent native commands or APIs elsewhere. Resolve placeholders from discovery; verify
  installed versions, flags, and timestamp formats before use.
- Supplied exports (paging CSV/JSON, chat export, previous handoff note, alert list) can
  substitute for live tools. Record their capture time and coverage, and mark live-state
  checks as **unverified** when live access is absent.
- Follow the team's existing handoff format if one exists in the repo, wiki, or chat; append
  any critical landmine sections from Step 4 it lacks rather than omitting them.

## Rules

1. **Read-only, and draft-only.** Never post to Slack/Teams, send emails, acknowledge or
   resolve pages, create or expire silences, update tickets, or change schedules or infra.
   Return the draft in-session (or to a requested local path) for human review.
2. **Verify current state—do not trust chat alone.** An incident marked "mitigated" in chat
   may still have elevated errors; a silence created "for 2 hours" may still be active or about
   to expire at 02:00 UTC; a rollback may have left GitOps auto-sync disabled. Check live state
   for every open issue, silence, and temporary workaround.
3. **Surface landmines first.** Active degradations, unremoved workarounds, expiring silences,
   paused deploy automation, recent unbaked deploys, and imminent maintenance go at the top—not
   buried in a chronological log.
4. **Never invent names, counts, or statuses.** Page counts, incident IDs, alert names,
   silence expiries, deploy versions, and ticket IDs come from retrieved sources. If a source
   could not be read, write "not checked", never "none" or "0".
5. **Empty is not "all quiet."** Zero pages, zero silences, or zero incidents may mean wrong
   escalation policy, wrong monitoring org/cluster, expired auth, or missing channel access.
   Verify scope and auth before reporting zero.
6. **Blameless and role-based.** Report load, response bottlenecks, and system health by
   rotation or team—never rank individuals by acknowledgement time or blame responders. Name
   the team or schedule; include individual names only if the user explicitly asks for
   escalation contacts.
7. **Protect sensitive data.** Do not paste customer PII, tokens, secrets, or raw log lines.
   If a restricted security incident occurred during the shift, reference its ID or note
   "restricted security incident—details omitted" and ask before summarizing it.
8. **UTC everywhere**, with the rotation's timezone in parentheses for key moments when known.
   Compute off-hours page counts only when the rotation's timezone is known; otherwise report
   by UTC hour and state that off-hours counts were not computed.
9. **Ask only when blocked.** Use sensible defaults (below), state them, and proceed.

## Step 0 — Discover the toolbox

```bash
# Optional discovery for a compatible shell; API connectors and offline files also work.
for c in pd amtool promtool pup datadog-ci kubectl oc tsh argocd flux \
         aws gcloud az gh glab jq; do
  command -v "$c" >/dev/null && echo "HAVE $c"
done
```

- **Connectors / MCP servers:** inspect the host's tool catalog or discovery interface for
  paging, incident management, chat, monitoring/alerting, GitOps/deploys, cloud health, issue
  tracking, and docs/wiki. Confirm access with a read-only status call or query.
- **Auth and scope:** confirm identity and target context before querying (`aws sts
  get-caller-identity`, `kubectl config current-context`, paging-tool account/org). Use the
  environment's documented access wrapper (e.g. `tsh kubectl`, `aws-vault exec`) when required.

Map what you found to capabilities:

| Capability | Used for | Examples (use what's present) |
|---|---|---|
| Paging & schedules | Shift window, pages, escalations, off-hours load | PagerDuty, Opsgenie, incident.io |
| Incident tool & chat | Declared incidents, workarounds, near-misses, previous handoff | Incident channels, team ops channel, Slack/Teams, incident.io/FireHydrant |
| Monitoring & silences | Currently firing alerts, active mutes/silences, SLO burn | Datadog, Prometheus/Alertmanager, Grafana, CloudWatch, New Relic |
| Runtime & GitOps | Unhealthy workloads, paused auto-sync, recent rollouts/rollbacks | `kubectl`/`oc`, Argo CD, Flux, Helm, CI/CD, deploy-repo git log |
| Cloud health & certs | Pending maintenance, provider events, expiring certificates | `aws health`, `aws rds describe-pending-maintenance-actions`, cert-manager |
| Issue tracker & docs | Open follow-ups, postmortem links, runbooks, prior handoff notes | Jira, Linear, GitHub/GitLab issues, wiki, `docs/` |

Show the user a one-line summary of what's available and what's missing, and note what each gap
costs (for example, no live monitoring access means active alerts and silences could not be
verified; no chat access means informal workarounds may be missed).

## Step 1 — Establish shift scope

Resolve and state in one short block:

| Field | Resolve from | If missing |
|---|---|---|
| Team / rotation / services | Prompt, paging schedule, escalation policy, or service tags | Ask; do not guess an escalation policy or pull every team's pages |
| Environment(s) | Prompt and verified contexts | Ask if ambiguous; do not default to production without confirming |
| Shift window (UTC) | Current/ending rotation interval from paging schedule, or explicit dates | Default to **last 7 days up to now (UTC)** and state it |
| Rotation timezone | Schedule metadata or prompt | Report UTC only; do not infer from the agent host |
| Previous handoff | Last shift's handoff doc or channel post | Note "not found" (limits carryover tracking) |

## Step 2 — Collect the six handoff pillars

### 2a. Live health right now

Check **current state** at handoff time (not just historical logs):
- Currently firing alerts and open/triggered/acknowledged paging incidents.
- Active SLO burn or exhausted error budgets for in-scope services.
- Unhealthy workloads: pods in `CrashLoopBackOff`/`ImagePullBackOff`/`Pending`, degraded
  deployments, failing health checks, or stuck rollouts:
  ```bash
  kubectl get pods -A --field-selector=status.phase!=Running,status.phase!=Succeeded
  ```

### 2b. Active silences, overrides, and landmines

Look specifically for temporary states that will surprise the incoming responder:
- **Active silences, downtimes, and disabled alerts:**
  ```bash
  amtool --alertmanager.url="$AM_URL" silence query
  ```
  Record who/which team created it (by role), why, and **exact expiry time (UTC)**. Flag
  silences expiring during the incoming shift (especially overnight) or with no expiry/reason.
- **Paused or overridden automation:** Argo CD apps with auto-sync disabled or `OutOfSync`,
  Flux `SUSPENDED=True` resources, frozen deploy pipelines, pinned versions or active rollbacks
  not yet rolled forward.
- **Temporary mitigations still in place:** cross-check incident channels and tickets from the
  shift for flipped feature flags, manually scaled replicas/DBs, traffic drained from an
  AZ/region, temporary rate limits/WAF rules, or bypassed checks—then verify whether each is
  still active live.
- **Imminent expiries and provider maintenance (next 7–14 days):**
  ```bash
  aws rds describe-pending-maintenance-actions
  aws health describe-events --filter eventStatusCodes=upcoming,open
  kubectl get certificates -A   # cert-manager, if present
  ```

### 2c. Incidents and notable events during the shift

- Declared incidents in the window: ID, declared severity, impact window (UTC), current status
  (`Open` / `Mitigated — monitoring` / `Resolved`), 1–2 sentence verified summary, postmortem
  status/link, and any action items needed during the next shift.
- Unpaged degradations or near-misses surfaced in team ops/support channels (e.g., manual
  interventions before an alert fired, customer reports with no alert).

### 2d. Paging load and recurring noise snapshot

- Total pages in the window, unique alert rules that paged, and off-hours pages (only if
  rotation timezone is known).
- Top 3–5 loudest alerts during the shift with episode counts and whether each was actionable
  or self-resolved.
- For any **known recurring alert** likely to page the incoming responder, include a one-line
  **"If it pages"** note with the verified runbook link or known safe action.
- Keep this concise. If chronic noise dominated the shift, recommend running `alert-audit`
  rather than attempting a 30-day audit inline.

### 2e. Recent deploys and upcoming changes

- **Unbaked recent changes:** production deploys, infra/config changes, or rollbacks from the
  last 24–48 hours (especially changes that have not yet hit peak traffic or weekly batch jobs).
- **Upcoming next 7 days:** scheduled maintenance windows, database/cluster upgrades, planned
  high-risk releases, migrations, or expected traffic events (launches, sales, batch runs) from
  change calendars, tickets, or team channels.

### 2f. Carryover items and continuity

- Open investigations, half-finished mitigations, pending PRs to remove temporary workarounds,
  or high-priority ops tickets created during the shift.
- **Continuity check:** compare against the previous shift's handoff (if available). Flag any
  workaround, silence, or carryover item that has now persisted for **2 or more shifts** so it
  does not silently become permanent.

## Step 3 — Cross-check and assign posture

1. **Reconcile claims against live state.** If chat says "silence removed", "auto-sync back
   on", or "back to normal", confirm against the live tool. Discrepancies go straight to
   "Watch first".
2. **Tag every carryover item and active workaround with one posture for the incoming on-call:**

| Posture | Meaning for incoming on-call |
|---|---|
| **Watch / act now** | Active degradation, expiring silence, risky recent deploy, or maintenance in < 48h |
| **If it pages** | Known recurring issue; quick-reference action and runbook link ready |
| **Follow up** | Needs attention during working hours this shift (remove workaround, complete postmortem, finish ticket) |
| **FYI** | Resolved cleanly; context only |

3. **Keep it skimmable.** A handoff nobody finishes reading fails its purpose. Aim for a brief
   an incoming responder can scan in 3–5 minutes, linking to full incident channels, tickets,
   and dashboards instead of pasting logs or long timelines.

## Parallelize

If the host supports delegation, collect independent sources in parallel (paging history &
schedules, live alerts/silences/workload health, incident channels & previous handoff,
deploys/GitOps/cloud maintenance, issue tracker) using the configured model or an appropriate
available model. Otherwise collect them sequentially. Keep sources inaccessible to workers in
the main session and do not pass credentials to workers. Give each worker the exact team/service
scope, shift window as UTC timestamps, and Rules 1, 2, 4, 5, 6, and 7 verbatim. Have them
return **raw facts, counts, links, and UTC timestamps**, not summaries or judgments. The main
agent reconciles chat claims against live state, assigns postures, and writes the handoff so
nothing is duplicated or missed.

## Step 4 — Draft the handoff

Return the draft in the current user session. If local file writing is available and the user
requested a path (or a handoff directory), write it there and report the path. Do not post,
email, or commit it (Rule 1).

```
# On-Call Handoff: <team / rotation> — DRAFT
<shift window UTC (local if known) · environment(s) · generated YYYY-MM-DD HH:MM UTC · status: agent-drafted, review before sharing>

## Status at handoff
<Healthy | Watching | Degraded | Active incident> — <1–3 sentences backed by live checks right now>

## Incoming on-call: watch first
<bulleted list of active issues, unremoved workarounds, silences expiring this shift, paused
 automation, unbaked deploys from the last 24–48h, and maintenance in the next 48h. If none
 verified, state what was checked>

## Active silences, overrides, and workarounds
| Item | Scope | Why it exists | Expires / review by (UTC) | Live state | Posture | Ticket / link |
|---|---|---|---|---|---|---|
| <silence / flag / paused sync / manual scale> | <service/env> | <incident or reason> | <timestamp or "no expiry"> | <Verified active / Unverified> | <Watch / Follow up> | <link or "none"> |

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
- **Upcoming (next 7d):** <maintenance windows, upgrades, planned launches/migrations with UTC times>

## Carryover items
| Item | Posture | Context / next step | Ticket | Shifts carried |
|---|---|---|---|---|

## Questions for outgoing on-call before sharing
<items only the outgoing responder knows: verbal escalations, undocumented workarounds, why a
 silence was created, whether a mitigated issue still feels fragile>

## Not checked / gaps
<unavailable tools, auth errors, live state not verified, rotation timezone unknown, previous
 handoff not found>
```

Drafting rules:
- Lead with what can wake up the next responder; put resolved history below it.
- Label anything from chat that could not be verified live as **Reported (unverified live)**.
- Flag any carryover or workaround persisting ≥ 2 shifts explicitly.
- Keep "DRAFT" until the outgoing responder reviews and removes it.

## Install

From the root of this repository:

For Claude Code on a POSIX-like shell:

```bash
mkdir -p "$HOME/.claude/skills"
dest="$HOME/.claude/skills/oncall-handoff"
if [ -e "$dest" ] || [ -L "$dest" ]; then
  printf 'Already exists: %s\n' "$dest"
else
  ln -s "$PWD/oncall-handoff" "$dest"
fi
```

Alternatively, copy this directory into a project's `.claude/skills/` directory.
Then invoke with `/oncall-handoff <team | rotation | escalation policy | "summarize this week's shift">`.
