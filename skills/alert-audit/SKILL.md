---
name: alert-audit
description: >
  Audits alerting for noise and blind spots: compares each alert's definition and routing
  with how it actually behaved (how often it fired, for how long, whether it flapped, whether
  it was silenced, and whether anyone acted on it), then recommends keep, tune, demote,
  merge, fix, or delete with backtested changes, and lists symptoms and past incidents that
  no alert covers. Tool- and platform-agnostic: uses whatever is available (Datadog,
  Prometheus/Alertmanager, Grafana, CloudWatch, New Relic, Sentry, PagerDuty/Opsgenie/
  incident.io, Slack/Teams, rule files and IaC). Use for "which alerts are noisy", "what's
  paging us most", "reduce on-call load", "is this alert's threshold right", "which alerts
  never fire", "do we have alerting gaps on X". Read-only.
compatibility: Requires an agent with read access to alert definitions and their firing history through files, APIs, CLIs, or connectors. No specific monitoring backend, paging tool, shell, MCP server, or subagent support is required.
---

# Alert Audit

Measure how each alert behaved, compare it to what it is for, and recommend keep, tune, demote, merge, fix, or delete—backed by firing/response history and backtesting—plus coverage gaps. Read-only: never edit, mute, silence, delete, or re-route alerts.

Follow `../sre-mode/SKILL.md` (especially **Configured Is Not Tested**, **Backtest Before Proposing Numbers**, **Separate Mechanism From Payload**, **Empty Is Not Clean**, and **IaC Is the Source of Truth**). Load `../../references/observability.md` and `../../references/aws.md` only for detected backends.

## Skill-Specific Rules

1. **Definitions alone are a lint, not an audit.** State plainly which one you delivered when firing history is unavailable.
2. **Quiet is not useless, and quiet is not healthy.** Never recommend deletion for silence alone; verify whether the alert *can* fire and routes to a live target.
3. **Noisy is not always an alert bug.** Separate "alert threshold/window is wrong" from "the system keeps breaking and the alert is right."
4. **Enough history.** Default lookback **30 days** (minimum 14; up to 90 days for "never fires" if retention permits). Less than 14 days → `insufficient data`.
5. **Actionability needs response evidence.** Without paging/incident/chat response history, write `response unknown`. An acknowledgement alone is not an action.
6. **Audit alerts, not people.** Report response by rotation/role, never by individual; redact raw alert payloads containing PII/tokens.

## Step 0 — Discover Toolbox

Reuse session discovery or `sre-stack` if loaded; otherwise check MCPs, exports, and CLIs (without installing):

```bash
for c in promtool amtool logcli pup datadog-ci aws gcloud az kubectl oc newrelic \
         sentry-cli pd terraform gh glab jq; do
  command -v "$c" >/dev/null && echo "HAVE $c"
done
```

Locate rule files/IaC (Terraform monitors, `PrometheusRule`, Alertmanager config, Grafana provisioning, mixins/chart overrides) and confirm identity/target. Summarize available vs. missing capabilities across **Alert definitions**, **Firing history**, **Routing**, **Response history**, **Silences/mutes**, **Underlying metrics**, and **Services/SLOs/incidents**, noting what each gap costs.

## Step 1 — Scope and Inventory

Resolve team, service, environment, monitor tag, route, or paging service (never default to the entire org or production). For one named alert, resolve its ID and skip broad inventory.

Record per alert: ID/name, query, threshold, window/`for:`, no-data/recovery behavior, declared severity, labels, runbook link, owner, created/last-modified times, owning file (or `UI-managed`), and current mute state.

**Resolve the actual route:** declared severity is a label; the route is the behavior. Verify whether a fire **pages a person**, **opens a ticket**, **posts to a channel**, **triggers automation**, or **does nothing**—and check that targets still exist (not archived channels, disabled paging services, or empty schedules).

**Group, then rank:** in large estates, rank by pages generated or firing episodes and analyze the loudest first; state how many were skipped.

## Step 2 — Measure Behavior

Fan out independent read-only lanes via `sre-collector` (with `../sre-mode/worker-contract.md` kickoff; sequentially if unavailable): definitions & routes, firing history, paging & response history, and incident history.

Measure per alert over the lookback:
- **Episodes** (transitions into firing) and **firing time** (total, median, p90 duration).
- **Self-resolved share** (cleared with no human action) and **flapping** (rapid re-fires, peak episodes/hour).
- **Timing pattern** (hour/weekday distribution; overlap with deploys, batch jobs, backups), **per-group spread** (one bad host/pod/tenant?), and **co-firing** (repeatedly starting within minutes of another alert).
- **Notifications sent** (pages, off-hours pages if rotation timezone is known) and **strongest response evidence** (weakest → strongest: acknowledged < channel thread < escalated/reassigned < linked to incident < followed by plausible mitigation; or `response unknown`).
- **Muted time** (share under silence/downtime/disabled), **able to fire** (query returns data; threshold reachable), and **real incidents caught** (and timing relative to impact start).

**Measurement traps:** sampled state (`ALERTS`) misses short fires—prefer transition history; check history retention; recreated alerts reset history; recent edits split history (judge only since edit); grouping/inhibition/`repeat_interval` make fires ≠ notifications; paging dedup keys merge alerts and auto-resolve looks like handling; ack + auto-resolve is self-resolved; severity labels drift from routes.

## Step 3 — Classify

State default thresholds (user-overridable); rank detection gaps (`Broken`, `Silenced`, `Stuck`) above noise:

| Verdict | Condition (over lookback) |
|---|---|
| **Insufficient data** | < 14 days usable history, or firing history unavailable |
| **Broken** | Cannot fire (no data, missing metric/label, unreachable threshold) or fires to nobody (dead target, actions disabled) |
| **Silenced** | Muted > 50% of lookback, or silence with no expiry/owner |
| **Stuck** | Firing continuously > 7 days |
| **Flapping** | ≥ 3 episodes within 1 hour on ≥ 3 separate days |
| **Noisy** | ≥ 10 episodes, ≥ 50% self-resolved within 10 minutes |
| **Unactionable** | ≥ 5 episodes with response history available, none beyond acknowledgement |
| **Duplicate** | ≥ 80% of episodes start within 5 minutes of another alert notifying the same people |
| **Misrouted** | Pages but handled next business day / reassigned; or non-paging alert was earliest signal of a declared incident |
| **Quiet — verified** | No fires, confirmed able to fire and route works |
| **Healthy** | Fires rarely, maps to actions/incidents, routed to actors, runbook present |

Match the **pattern** to choose the right lever:
- *Short self-clearing spikes* → longer window/`for:` or threshold above normal peak.
- *Oscillates around threshold* → hysteresis (separate recovery threshold) / longer window.
- *Same hour daily/weekly* → fix/reschedule job, guard condition, scheduled downtime last resort.
- *Fires during rollouts* → rollout-tolerant condition or fix readiness/surge.
- *Ratio alert at low traffic* → minimum-volume guard on denominator.
- *One bad member* → fix member, don't raise global threshold.
- *Always co-fires* → group/inhibit; page on symptom, demote cause.
- *Cause metric with no user impact* → demote to ticket/dashboard; page on user symptom/SLO burn.
- *Long-running, ignored* → fix, lower to owned ticket, or retire with system.
- *Fires, acted on, recurs* → **System problem surfaced** (not an alert change).

## Step 4 — Propose and Backtest

Propose **one change and at most one alternative** per needing alert (none for `insufficient data`):
1. **Backtest** against underlying metrics at step ≤ evaluation interval, emulating `for:` / multi-period duration. Report `episodes now → proposed` and state the resolution used (label `untested` if metrics/resolution unavailable).
2. **Preserve true positives:** confirm every real incident caught in the lookback still fires and report **added detection delay**. Never recommend a change that drops a real incident without flagging it.
3. **Derive thresholds from observed distributions** (quote e.g. 30d non-incident p99).

**Constraints before recommending:**
- **Dead-man's switches / heartbeats** (`Watchdog`): firing continuously is expected; verify absence detection.
- **Automation-driving alerts:** autoscaling, failover, webhooks, composite/SLO parents, inhibition sources—find dependents before tuning/deleting.
- **Rare-event alerts:** disk full, cert/token expiry, backup/replication failure, quota exhaustion—keep, verify ability to fire and lead time.
- **Sole detector:** never delete/demote without a replacement firing at least as early.
- **Generated rules / compliance alerts:** point to mixin/chart overrides; mark compliance/unknown-purpose alerts `Needs owner confirmation`.

## Step 5 — Coverage Gaps (Bounded Pass)

List concrete gaps (do not design a full monitoring strategy):
- **Missed/late detections** from incident history and postmortems.
- **Services lacking user-facing symptom/SLO alerts** (having only CPU/memory/restart alerts).
- **Unwatched finite limits:** disk, DB connections, queue depth/age, cert/credential expiry, backup success.
- **Hygiene:** paging alerts missing runbook link, owner label, or staffed escalation policy.

For any proposed new alert, confirm the signal exists by querying it, derive and backtest a starting threshold, and label it a starting point.

## Step 6 — Report

Rank by **risk first (detection gaps), then page load removed (off-hours first)**:

```markdown
## Scope
<teams/services, env, alert sources, lookback UTC, conditions, tools, response history availability, assumptions>

## Summary
<N alerts analyzed: counts per verdict. Pages: total, off-hours (or "not computed"), top-5 share.
 Projected pages if tested changes applied (or "not backtested")>

## Broken, silenced, or stuck (act first)
<detection gaps with evidence>

## Recommendations
| Alert | Notifies | Episodes / firing time | Median duration | Self-resolved | Response | Verdict | Pattern | Proposed change (alt) | Backtest: episodes now → proposed | Incidents still caught / added delay | Risks / notes | Where to change |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

## Coverage gaps
<missed/late detections, missing symptom alerts, unwatched limits, hygiene>

## System problems surfaced
<noisy alerts reflecting recurring real faults — reliability work, not alert tuning>

## Needs owner confirmation
<required, automation-linked, or unclear-purpose alerts>

## Not checked / gaps
<unread sources, short history, missing response history, untested proposals, skipped alerts>
```
