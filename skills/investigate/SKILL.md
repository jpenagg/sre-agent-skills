---
name: investigate
description: >
  Tool- and platform-agnostic incident investigation. Gathers evidence from whatever
  observability, infrastructure, deploy, error-tracking, and chat tools are available (any
  CLI or MCP server: Datadog, Prometheus/Grafana, New Relic, CloudWatch, Sentry, kubectl/oc,
  AWS/GCP/Azure, Argo CD/Flux/Helm, Slack/Teams, git) and correlates it into a UTC timeline
  with ranked, evidence-cited hypotheses and an explicit list of gaps. Use when asked to look
  into an alert, spike, outage, or incident: "why did errors/latency/CPU/memory spike on X
  around 14:20", "look at this alert URL", "investigate this incident channel", "was there a
  deploy before this". Starts from an alert/dashboard link, an incident channel or ticket, or
  a plain description. Read-only.
compatibility: Requires an agent with read access to relevant evidence through files, APIs, CLIs, or connectors. No specific cloud, shell, MCP server, or subagent support is required.
---

# Incident Investigator

Collect evidence and correlate it. Do not fix things. Output a UTC timeline, ranked evidence-cited hypotheses, and explicit gaps.

Follow the shared operating rules, privacy guardrails, and principles in `../sre-mode/SKILL.md` (especially **Empty Is Not Clean**, **Claims Are Not Evidence**, and **Separate Mechanism From Payload**). Load provider command snippets from `../../references/observability.md`, `../../references/kubernetes.md`, `../../references/aws.md`, and `../../references/iac-gitops.md` only for detected tools.

## Skill-Specific Rules

1. **Strictly read-only.** Never restart, scale, roll back, edit, apply, sync, mute alerts, post messages, or shell into workloads (`kubectl exec`). If a check needs write or exec access, list it as a gap and state what it would show.
2. **Confirm metrics by querying.** Listing endpoints are often incomplete; never invent metric names, labels, services, clusters, or channels.
3. **UTC everywhere**, with the user's timezone in parentheses when known. Never infer the user's timezone from the agent host.
4. **Work from exports when live access is absent.** Record capture times and coverage; never present current-state or exported snapshots as historical evidence outside their coverage.
5. **Ask only when blocked.** If scope is ambiguous by more than an hour or the target is unknown, ask. Otherwise state assumptions and proceed.

## Step 0 — Discover the Toolbox

Reuse your session discovery table or `sre-stack` rule if already loaded. Otherwise inspect available MCP connectors, exports, and CLIs (without installing anything):

```bash
for c in kubectl oc helm argocd flux aws gcloud az datadog-ci pup promtool logcli \
         grafana-cli newrelic sentry-cli gh glab jq; do
  command -v "$c" >/dev/null && echo "have: $c"
done
```

Confirm auth with a cheap read-only status call per tool you plan to use (using any environment-documented access wrapper or profile if plain commands fail auth—never source arbitrary startup files). Note token lifetimes on long investigations.

Show one compact capability/gap block across these categories:

| Category | Purpose | Examples |
|---|---|---|
| Metrics | Time series, monitors/alerts | Datadog, Prometheus/Thanos, Grafana, New Relic, CloudWatch, Azure Monitor, GCP Monitoring |
| Logs | Error classes, counts | Datadog Logs, Loki, Elasticsearch/OpenSearch, CloudWatch Logs, GCP Logging |
| Traces / APM / errors | Failing paths, downstream deps, exceptions | Datadog APM, Tempo, Jaeger, New Relic, Sentry, Honeycomb |
| Alerting / paging | What fired, when | Datadog monitors, Alertmanager, PagerDuty, Opsgenie, Grafana alerts |
| Orchestration | Current state, rollouts, scaling | `kubectl`/`oc`, ECS, Nomad |
| Deploys / config | What changed, when | Argo CD, Flux, Helm history, CI/CD runs, deploy-repo git log |
| Cloud | Managed DBs, caches, queues, LBs | `aws`, `gcloud`, `az` |
| Human context | Timeline, actions, claims | Slack/Teams incident channels, incident tool, ticket |

Carry every missing or unauthenticated category into `Not checked / gaps`.

## Step 1 — Establish Scope

### 1a. From a link, ID, channel, or ticket

Open the object and extract **its own queries and metadata** rather than relying on prose:

| Input | Extract |
|---|---|
| Alert / monitor link or ID | Query/expression, thresholds, scope labels/tags, trigger times |
| Dashboard link | Widget queries, template variables, URL time range (often epoch **ms**) |
| Metrics/logs explorer link | URL-decoded query and exact scope |
| Incident tool / ticket | Declared/mitigated/resolved times, severity, affected services, linked alerts |
| Chat incident channel | Search by date/keywords (including archived); read **oldest-first**; follow forwarded messages/cross-channel links one level deep; harvest links, milestones, actions taken, and theories (as claims) |

### 1b. From a description

State assumptions in one short block:
- **Symptom:** errors/5xx, latency, CPU, memory/OOM, restarts, queue/backlog, saturation, disk, DNS, timeouts (ask if missing).
- **Target:** service/workload/host mapped to verified backend label names (ask if missing).
- **Environment:** verified context/account/project/region (ask if ambiguous; never default to production).
- **Window:** "around 14:20" → ±30m; "now" → last 1h; ask if ambiguous by > 1h.
- **Timezone:** explicit offset, IANA zone, or source timezone (ask if a clock time lacks one).

### 1c. Window, episodes, baseline

- **Window:** *first symptom − 30m* to *resolution + 15m*. Convert cleanly to UTC and Unix seconds/ms per backend API (handle DST explicitly; do not assume GNU vs. BSD `date` flags).
- **Episodes:** if spanning more than a few hours or reopened, split into episodes using the alert's own query at hourly resolution. Analyze each episode's 30–60m lead-up and explain quiet stretches.
- **Baseline:** same length and time of day. **Check that it is clean**—incidents cluster, so fall back to the same weekday a week earlier if yesterday is contaminated. If every baseline shows the symptom, flag it as **recurring**.

## Step 2 — Known Issues

Spend a minute checking agent memory (if present), repo `README`/`docs/`/`runbooks/`/postmortems, and past incidents for the same alert/service. Treat matches as hypotheses to test against today's data, noting contradictions.

## Step 3 — Map Symptoms to Signals

Translate each item to verified backend names and confirm it returns data. **Always check changes in the window**, whatever the symptom.

| Symptom | Signals | State checks |
|---|---|---|
| Errors / 5xx | Request count by status code **and failure-mode label** (proxy response flags, error class), error-tracking issues | Proxy/mesh/LB connection limits, recent config changes |
| Latency | p50/p95/p99 by endpoint, downstream dependency latency | Dependency map, slow traces |
| CPU | Usage vs. request/limit, throttling | Autoscaler targets, node pressure |
| Memory / OOM | Working set vs. limit, OOM kills | Last termination reasons/times, restart counts |
| Restarts | Restart counts, probe failures | Pod/instance events (short retention), previous-container logs |
| Queue / saturation | App-server/worker queue depth, worker busy %, connection pools | Autoscaler min/max/targets, replica counts over time |
| Managed dependency | DB/cache/queue/LB metrics | Cloud provider metrics and events (failovers, maintenance) |
| "Something changed" | Deploy/rollout events, config syncs, feature-flag changes | Deploy tool history, deploy-repo git log |

## Step 4 — Collect and Sanity-Check

Fan out independent lanes (metrics/alerts, orchestration state, deploy history, cloud, chat) via fresh `sre-collector` workers with `../sre-mode/worker-contract.md` kickoff, passing exact scope, tools/contexts, episodes/baseline in Unix seconds, and alert query (keep inaccessible MCPs in the main thread; run sequentially if delegation is unavailable). For long or multi-episode incidents, log checkpoints via `../evidence-log/SKILL.md`.

**Sanity-check lane returns against normal behavior:**
- Old ReplicaSets/revisions at 0 replicas are rollback history, not failed rollouts.
- Deploy-tool history is often capped (~10 syncs); missing entries mean trimmed, not lost.
- A deploy during the incident may be **the fix**; cross-check actions harvested from chat.
- "No OOMs/restarts now" proves nothing if current pods/instances were created after the incident.
- Autoscaler `desired < min` is normal right after `min` was raised.
- Re-verify any surprising claim directly with one targeted query.

Consult `../../references/observability.md` for universal query traps (counters vs. rates, cumulative gauges, duplicate series, rollout double-counting, result caps, retention).

### Deploys: Rollout Mechanics vs. Contents

1. **When:** combine deploy-tool history, rollout events, and the durable deploy-repo git log (`../../references/iac-gitops.md`). Pair commits with rollout/sync events—merge time is not deploy time.
2. **Rollout or contents?** Before diffing commits, check whether bursts follow rollouts carrying **different** versions, appear in baseline, or skip some rollouts (fleet size/traffic/time differences). If bursts follow many versions, the fault is rollout mechanics (surge, cold starts, connection churn, scaling)—skip the per-commit diff.
3. **Deploy → code (only when one deploy is suspect):** compare old vs. new image tag/SHA and flag commits touching the failing path.

## Step 5 — Correlate, Challenge, and Report

For high-severity or contested root causes, run `../interrogate/SKILL.md` to try to falsify the leading hypothesis before reporting.

```markdown
## Scope
<symptom, target, environment, window + episodes UTC (local), baseline used and why,
 starting input, tools used per category, assumptions>

## Toolbox and gaps up front
<one line per category: tool used, or "unavailable — reason">

## Known issues
<match and where recorded; where today's data agrees or disagrees, or "none found">

## Timeline (UTC)
| Time | Source | Observation |
|---|---|---|

## What shipped (only if one deploy is the suspect)
<commit table, or "Bursts follow N different versions → rollout mechanism; diff skipped">

## Hypotheses (ranked)
1. <cause> — evidence: <timeline rows>; against: <what doesn't fit>; correlation or causation
<also: claims from chat/tickets/AI summaries checked and found unsupported>

## Not checked / gaps
<missing tools, auth, retention, truncated results, disabled labels, checks needing write/exec access>

## Suggested next steps (not executed)
<read-only follow-ups, or decisions for the user>
```

Report rules: every hypothesis cites timeline rows; distinguish correlation from causation; quote retrieved numbers; state plainly when data contradicts the user's or team's framing; refer to people by role.
