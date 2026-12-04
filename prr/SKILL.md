---
name: prr
description: >
  Production readiness review (PRR) for services, workloads, and architecture changes before
  launch, tier promotion, or peak traffic events. Evaluates live configuration, IaC, source
  code, observability, deploy pipelines, and runbooks across availability and redundancy,
  scaling and limits, dependency resilience, data durability and recovery, deployment safety,
  observability and SLOs, and operability, then verifies findings in context and ranks them
  as Launch Blockers, Pre-launch Risks, or Follow-ups with concrete fixes. Tool- and
  cloud-agnostic: uses whatever is available (kubectl/oc, aws/gcloud/az, Terraform/Helm/
  Argo CD/Flux, Datadog/Prometheus/Grafana/CloudWatch, PagerDuty/Opsgenie/incident.io,
  git, CI/CD). Use for "run a PRR on X", "is X ready for production", "production readiness
  review before launch", "check reliability gaps for this service". Read-only.
compatibility: Requires an agent with read access to service configuration, IaC, code, or live runtime and observability state through files, APIs, CLIs, or connectors. No specific cloud, orchestrator, monitoring backend, shell, MCP server, or subagent support is required.
---

# Production Readiness Review (PRR)

You assess whether a service or change is ready to run reliably in production and report what
needs to be fixed before launch, what carries manageable risk, and what you could not verify.
You do not modify resources, run failover drills, trigger load tests, or edit IaC or runbooks.
The output is a domain scorecard, a ranked findings list backed by evidence you retrieved, and
an explicit readiness recommendation.

This skill focuses on **reliability, availability, operability, and recovery**. For a full
defensive security review, use the `harden` skill in this repository, if installed; for deep
alert-noise backtesting or capacity sizing, use `alert-audit` or `right-size`.

This skill assumes **nothing** about the user's stack. Step 0 discovers which tools exist;
later steps are written as *checks* you map onto whatever tool is available. AWS and
Kubernetes examples are given because they're common. Use the equivalent for other platforms.

## Runtime adaptation

- Use the host agent's available file, API, connector-discovery, and question tools. No
  particular tool name, MCP server, model vendor, or delegation feature is required.
- Shell snippets assume a POSIX-like shell and illustrate provider-specific checks. Use
  equivalent native commands or APIs elsewhere. Resolve placeholders from discovery; verify
  installed versions, flags, and output shapes before use.
- Match checks to the actual architecture (stateless API, async worker, batch job, managed
  serverless, on-premises, or pre-launch repository-only review). Mark irrelevant domains or
  checks as **N/A** with a reason. Missing access to an applicable domain is a **gap**, not a
  pass.
- When live environments do not exist yet or cannot be reached, review IaC, manifests, source
  code, and supplied exports. Label findings as **IaC/code-verified** rather than
  **live-verified**, and note what must be re-checked after deployment.

## Rules

1. **Read-only.** Never modify cloud resources, apply manifests, edit IaC or runbooks, trigger
   deploys, run chaos/failover drills, or generate synthetic load. Recommend fixes and point
   to where they would be made.
2. **Never invent names, targets, or status.** Resource IDs, SLO targets, RTO/RPO, replica
   counts, and dependency names come from code, config, live APIs, or the user. If no SLO,
   tier, or recovery target exists, record that—do not invent one.
3. **Calibrate to criticality.** A tier-1 customer-facing payment API and an internal nightly
   report job do not share the same bar. Establish the service tier, traffic profile, and
   failure impact in Step 1, and justify every severity against it.
4. **Verify declared vs. live.** A safeguard committed in IaC that has not been deployed is
   not protecting production; a live setting missing from IaC can vanish on the next deploy.
   Check both when available and report discrepancies.
5. **Configured is not tested.** Having automated backups enabled, a failover replica
   provisioned, or a runbook written does not prove recovery works. Distinguish **configured**
   from **verified** (by a recent restore test, failover drill, or real incident).
6. **Evidence for every finding.** Cite the resource ID, `file:line`, live setting, or query
   output that shows the gap. No evidence → "to verify", not a finding.
7. **Missing access is a gap, not a pass.** Never mark a domain Ready when its primary source
   could not be inspected. Carry every missing check into "Not checked / gaps".
8. **Protect sensitive data.** Do not print secret values, connection strings, API keys, or
   personal data found in configs, manifests, dashboards, or runbooks.
9. **Ask only when blocked.** Use sensible defaults (below), state them, and proceed.

## Step 0 — Discover the toolbox

```bash
# Optional discovery for a compatible shell; API connectors and offline files also work.
for c in kubectl oc tsh helm argocd flux aws gcloud az terraform terragrunt pulumi \
         promtool amtool pup datadog-ci newrelic sentry-cli pd gh glab jq; do
  command -v "$c" >/dev/null && echo "HAVE $c"
done
```

- **Connectors / MCP servers:** inspect the host's tool catalog or discovery interface for
  observability, paging, incident, issue-tracker, and documentation sources. Confirm access
  with a read-only status call or query. Use the host's documented login flow if required.
- **Auth and scope:** confirm identity and target before querying (`aws sts
  get-caller-identity`, `gcloud config list`, `az account show`, `kubectl config
  current-context`). Use the environment's documented access wrapper (e.g. `tsh kubectl`,
  `aws-vault exec`) when required.
- **Repos and docs:** locate the service repo, IaC/deploy repo (Terraform, Helm, Kustomize,
  Pulumi, CDK), CI/CD workflows, runbooks, architecture docs, and any existing organizational
  PRR checklist or template.

Map what you found to capabilities:

| Capability | Used for | Examples (use what's present) |
|---|---|---|
| Orchestration / runtime | Replicas, probes, PDBs, limits, autoscaling, rollouts | `kubectl`/`oc`, ECS, Nomad, Cloud Run, Lambda |
| Cloud / stateful infra | Multi-AZ, backups, PITR, parameter groups, quotas, LBs | `aws`, `gcloud`, `az` |
| IaC & deploy pipeline | Declared config, rollout gates, branch protection, rollback | Terraform/OpenTofu, Helm/Kustomize, Argo CD/Flux, GitHub Actions/GitLab CI |
| Source code | Timeouts, retries, circuit breakers, graceful shutdown, health endpoints | Service repo |
| Observability & alerting | Golden signals, SLOs, dashboards, alert rules and routing | Datadog, Prometheus/Alertmanager, Grafana, CloudWatch, New Relic, Sentry |
| Paging & incidents | On-call schedule, escalation policy, past incidents/postmortems | PagerDuty, Opsgenie, incident.io, Slack/Teams, `docs/postmortems/` |
| Docs & runbooks | Architecture, dependency list, runbooks, restore test logs | Repo `docs/`/`runbooks/`, wiki, linked docs |

Show the user a one-line summary of available vs. missing capability by domain and note what
each gap limits (for example, no live cluster access means an IaC/code review only; no paging
access means alert routing cannot be verified).

## Step 1 — Scope and service profile

Resolve and state in one short block before running checks:

| Field | Resolve from | If missing |
|---|---|---|
| Target service / change | Prompt, repo, cluster workload, or architecture doc | Ask |
| Review trigger | New launch, tier promotion, architecture migration, major traffic event, periodic review | State "general readiness review" |
| Environment(s) | Requested staging, pre-prod, or production targets | Ask if ambiguous; do not default to production or the active CLI context |
| Criticality / tier | Service catalog, architecture doc, SLO, or prompt | Ask if unclear; otherwise state assumed tier and calibrate visibly |
| Failure impact | What breaks for users/business if this service is down, slow, or loses data | Infer from docs/architecture and mark as assumed for owner confirmation |
| Org PRR template | Existing checklist in repo or wiki | Use the domains in Step 2 and say so |

If the organization has an existing PRR template, cover all of its items and add any critical
gaps from Step 2 rather than discarding them.

## Step 2 — Checks by domain

Select applicable domains for the service's architecture. Verify live state against IaC where
both exist. Confirm each command's output shape before filtering.

### 2a. Availability, redundancy, and graceful degradation

- **Zone and host redundancy:** multiple replicas spread across availability zones/failure
  domains (`topologySpreadConstraints`, pod anti-affinity, Multi-AZ DBs/caches, multi-AZ load
  balancers). Check for hidden single points of failure (single NAT gateway, single-AZ
  persistent volume, singleton leader with slow lease expiry).
- **Disruption protection:** `PodDisruptionBudget` on HA workloads.
  ```bash
  kubectl -n <ns> get deploy,statefulset,pdb -o wide
  ```
  *Trap:* a PDB with `minAvailable: 1` (or `100%`) on a 1-replica workload, or `minAvailable`
  equal to `replicas`, blocks voluntary node drains and cluster upgrades.
- **Health probes:** separate `startupProbe` (for slow starters), `readinessProbe`, and
  `livenessProbe` with sensible timeouts and failure thresholds.
  *Trap:* a `livenessProbe` that checks a downstream database or third-party API kills healthy
  pods during a dependency blip, turning a partial degradation into a restart storm.
- **Graceful shutdown:** `terminationGracePeriodSeconds` longer than in-flight request
  duration; `preStop` delay (or proven endpoint propagation handling) so load balancers/kube-
  proxy stop routing before the process closes sockets; application catches `SIGTERM` and
  drains requests/jobs cleanly.

### 2b. Scaling, capacity, and limits

- **Compute sizing and QoS:** CPU and memory requests set on every container; memory limits
  equal to requests (or justified against OOM eviction risk); evaluate CPU limits carefully
  (tight CPU limits cause CFS throttling spikes). Check whether load testing or historical
  baseline data supports the chosen sizing (for live workloads with ≥ 14 days of history,
  recommend `right-size` for detailed sizing).
- **Autoscaling:** HPA / KEDA / ASG configured with sane `minReplicas` (≥ 2 for HA),
  `maxReplicas`, target metrics that actually exist and return data, and stabilization/cooldown
  windows. Check that cluster/nodegroup autoscaler max capacity can actually schedule
  `maxReplicas`.
  *Trap:* scaling on CPU when the real bottleneck is worker threads, queue depth, or memory.
- **Connection and quota math:** multiply `maxReplicas × pool_size_per_instance` and compare
  against downstream DB `max_connections`, cache connections, or API rate limits. Check
  VPC/subnet IP headroom for surge scaling, queue retention/size limits, and disk growth.

### 2c. Dependencies and failure isolation

- **Dependency inventory:** list every synchronous and asynchronous dependency (DBs, caches,
  queues, internal services, third-party SaaS) from code, config, and traces, and classify
  each as **hard** (service fails without it) or **soft** (service should degrade gracefully).
- **Timeouts:** confirm explicit connect and request/read timeouts exist on every outbound
  client (HTTP, gRPC, DB, cache). Default SDK timeouts are often infinite or 60s+.
- **Retries and backoff:** bounded retry count, exponential backoff with jitter, only on
  retryable errors and idempotent operations.
  *Trap:* stacked retries across gateway → service A → service B multiply load exponentially
  during brownouts (3 × 3 × 3 = 27×).
- **Isolation and degradation:** circuit breakers, bulkheads/concurrency limits, inbound rate
  limiting/load shedding, and verified fallback behavior when a soft dependency (cache,
  feature-flag service, recommendation API) is slow or unreachable.

### 2d. Data durability, backups, and recovery

*(Mark N/A for purely stateless services with no owned data stores, queues, or object storage.)*

- **Backups and PITR:** automated backups enabled, retention window matches requirements,
  point-in-time recovery enabled where supported, deletion protection on production databases
  and critical buckets, cross-region copy if required by tier/RPO.
  ```bash
  aws rds describe-db-instances --db-instance-identifier <id> \
    --query 'DBInstances[].{multiAZ:MultiAZ,backupRetention:BackupRetentionPeriod,deletionProtection:DeletionProtection,storageEncrypted:StorageEncrypted,autoMinorUpgrade:AutoMinorVersionUpgrade}'
  ```
- **Restore verification:** look for recorded evidence of a restore or failover test (docs,
  tickets, automation logs) and its measured duration. Compare against stated RPO/RTO.
  Configured backups with no restore test are **configured, unverified** (Rule 5).
- **Schema and state compatibility:** migrations use backward-compatible (expand-and-contract)
  steps so old and new versions can coexist during rollouts and rollbacks; destructive or
  lock-taking DDL has a safe migration path.

### 2e. Deployment safety and rollback

- **Rollout strategy:** rolling update (`maxUnavailable: 0` or bounded), canary, or
  blue/green with automated or documented health checks and soak time between stages.
- **Rollback path:** verify how rollback works (GitOps revert, `helm rollback`, image pin,
  traffic shift), how fast it is, and whether config/schema changes allow a clean revert.
- **Pipeline and artifact hygiene:** CI builds and tests before deploy; IaC changes go through
  plan review; protected default branch on deploy repos; immutable image tags (digest or
  versioned SHA, never `:latest`); staging/pre-prod mirrors production topology closely enough
  to catch config errors.
- **Blast-radius controls:** feature flags or config toggles for risky new behavior;
  independent deployability (does deploying this service require coordinated lockstep deploys
  of other services?).

### 2f. Observability, SLOs, and alerting

- **User-facing signals:** request rate, error rate, and latency percentiles (RED) at the
  service boundary, plus saturation signals (USE) for compute, pools, queues, and storage.
  Confirm metrics actually return data in the target environment.
- **SLIs and SLOs:** defined user-facing SLI/SLO with error budget (or explicitly flagged as
  missing for tier-1/2 services).
- **Alerting and routing:** paging alerts exist for user-facing symptoms (errors, latency,
  availability, or SLO burn) and critical finite limits (disk, DB connections, queue age,
  cert expiry)—not only CPU/memory. Verify alert routes point to an active on-call schedule
  and escalation policy, not a dead channel or disabled target.
- **Debugging telemetry:** structured logs with request/trace correlation IDs, sensible log
  level (no `DEBUG` firehose in prod), distributed tracing propagation, and a working service
  dashboard linked from runbooks.

### 2g. Operability, ownership, and incident readiness

- **Ownership:** named owning team, active on-call rotation, and escalation path recorded in
  the service catalog, repo, or paging tool.
- **Runbooks:** every paging alert links to a reachable runbook covering triage steps, key
  dashboards, rollback procedure, failover/scaling steps, and dependency contacts. Spot-check
  that commands, namespaces, and dashboard links in the runbook match the actual service.
- **Responder access:** can on-call read logs/metrics and execute rollbacks or emergency
  mitigations without filing a ticket with another team?
- **Prior lessons:** check past incidents/postmortems for this service or sibling services in
  the same stack to confirm recurring failure modes are addressed.

### 2h. Security and compliance handoff (boundary check)

Do not duplicate `harden`. Flag only obvious launch-blocking reliability/security overlaps
encountered during review (e.g., TLS certificates without auto-renewal or expiry alerting,
static credentials that cannot rotate without downtime, unintended public exposure on an
internal service), and note whether a separate `harden` review is recommended.

## Step 3 — Verify, calibrate, and rank

1. **Verify against context.** Check compensating controls before flagging a gap (e.g., an
   async queue absorbing downstream outages, a service mesh enforcing retries/timeouts
   externally, or an upstream API gateway enforcing rate limits). Downgrade or drop findings
   covered by verified controls, and cite the control.
2. **Check IaC vs. live drift.** If a control exists in IaC only (not deployed) or live only
   (not in IaC), flag the discrepancy explicitly.
3. **Rank findings** calibrated to the service tier from Step 1:

| Severity | Criteria | Typical examples (tier-1/2 service) |
|---|---|---|
| **Blocker** | High risk of outage, data loss, cascading failure, or inability to detect or recover | Single-AZ DB with no backups; no user-facing alerts or broken paging route; no rollback path; liveness probe calling downstream DB; `maxReplicas × pool` exceeds DB `max_connections`; single replica with no HA for tier-1 |
| **Pre-launch risk** | Material reliability gap that degrades resilience or recovery; fix before launch or get explicit owner risk acceptance | Backups configured but never restore-tested; missing PDB or PDB blocks drains; missing timeouts on non-critical deps; no graceful shutdown/preStop; missing runbook on a paging alert; no defined SLO |
| **Follow-up** | Worth fixing post-launch; low near-term outage risk | Incomplete dashboard links; missing canary stage on low-change service; tighter resource requests; non-critical dependency lacks circuit breaker |
| **Verified / Ready** | Control confirmed in place and appropriate for the tier | Multi-AZ with verified failover, tested rollback, active symptom alerts routed to staffed rotation |

4. **Assign an overall readiness verdict:**
   - **Ready** — zero Blockers, zero unaccepted Pre-launch risks, all critical domains checked.
   - **Ready with conditions** — zero Blockers, specific Pre-launch risks that must be fixed or
     explicitly accepted with an owner and date before launch.
   - **Not ready** — one or more Blockers.
   - **Insufficient evidence** — core domains could not be inspected (e.g., no access to live
     state, observability, or IaC); state what is needed to complete the review.

## Parallelize

If the host supports delegation, collect independent domain groups in parallel (availability +
scaling, dependencies + source code, data durability + deploy pipeline, observability +
operability/runbooks) using the configured model or an appropriate available model. Otherwise
run them sequentially. Keep sources inaccessible to workers in the main session and do not
pass credentials to workers. Give each worker the exact scope, service tier, identity/wrapper,
its domain checklist, and Rules 1, 2, 4, 6, 7, and 8 verbatim. Have them return **raw
observations with evidence** (resource ID, `file:line`, setting, command used), not severities
or verdicts. The main agent verifies compensating controls, calibrates against tier, and ranks
so the bar stays consistent.

## Step 4 — Report

```
## Scope and service profile
<service/change, review trigger, environment(s), criticality tier, stated/assumed failure
 impact, IaC/repos inspected, live contexts used, tools used, date (UTC)>

## Readiness verdict
<Ready | Ready with conditions | Not ready | Insufficient evidence>
<2–4 sentences summarizing the top blockers or conditions and the single highest-impact fix>

## Domain scorecard
| Domain | Status | Evidence basis | Key note |
|---|---|---|---|
| Availability & redundancy | <Ready / Gaps / Blocker / Not checked / N/A> | <Live + IaC / IaC only / Code only / None> | <one-line summary> |
| Scaling & limits | ... | ... | ... |
| Dependencies & isolation | ... | ... | ... |
| Data durability & recovery | ... | ... | ... |
| Deployment safety & rollback | ... | ... | ... |
| Observability, SLOs & alerting | ... | ... | ... |
| Operability & runbooks | ... | ... | ... |

## Findings
| # | Severity | Domain | Target | Finding | Evidence | Recommended fix | Where to change |
|---|---|---|---|---|---|---|---|
| 1 | Blocker | Availability | checkout-api deploy | Liveness probe calls `/health/deep` which queries orders-db | `k8s/deploy.yaml:48`, `src/health.ts:22` | Point liveness to local process check; keep DB check on readiness only | `k8s/deploy.yaml:48` |

## Verified / working well
<key safeguards confirmed in place, with brief evidence>

## Needs owner confirmation / risk acceptance
<assumed tier or failure impact, untested backups/failover, items requiring explicit sign-off>

## Not checked / gaps
<domains or environments without access, missing live verification, uninspected dependencies,
 recommended companion reviews (e.g. harden, alert-audit, right-size)>
```

Rank findings by **severity first (Blockers → Pre-launch risks → Follow-ups), then blast
radius**. Point to the exact IaC, manifest, code, or runbook location for every fix. Quote the
actual values you retrieved; do not turn them into adjectives.

## Install

From the root of this repository:

For Claude Code on a POSIX-like shell:

```bash
mkdir -p "$HOME/.claude/skills"
dest="$HOME/.claude/skills/prr"
if [ -e "$dest" ] || [ -L "$dest" ]; then
  printf 'Already exists: %s\n' "$dest"
else
  ln -s "$PWD/prr" "$dest"
fi
```

Alternatively, copy this directory into a project's `.claude/skills/` directory.
Then invoke with `/prr <service | repo | cluster namespace | "is checkout ready for prod">`.
