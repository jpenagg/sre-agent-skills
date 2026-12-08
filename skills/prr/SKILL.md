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

Assess whether a service or change is ready to run reliably in production. Report Launch Blockers, Pre-launch Risks, Follow-ups, and what could not be verified. Read-only: never modify resources, run failover drills, trigger load tests, or edit IaC/runbooks.

Focus on **reliability, availability, operability, and recovery**. Route full defensive security reviews to `../harden/SKILL.md`, alert-noise backtesting to `../alert-audit/SKILL.md`, and capacity sizing to `../right-size/SKILL.md`.

Follow `../sre-mode/SKILL.md` (especially **Calibrate to Blast Radius**, **Verify Live State**, **Configured Is Not Tested**, **Empty Is Not Clean**, and **IaC Is the Source of Truth**). Load `../../references/kubernetes.md`, `../../references/aws.md`, and `../../references/iac-gitops.md` only for detected tools.

## Skill-Specific Rules

1. **Match checks to the real architecture.** Mark irrelevant domains **N/A** with a reason; missing access to an applicable domain is a **gap**, never a pass.
2. **Label evidence basis.** Distinguish **live-verified** from **IaC/code-verified** (noting what must be re-checked after deploy).
3. **Never invent targets or tiers.** If no SLO, tier, or RPO/RTO exists, record its absence.
4. **Conform to org templates** when present, appending any critical gaps from Step 2 they omit.

## Step 0 — Discover Toolbox

Reuse session discovery or `sre-stack` if loaded; otherwise check MCPs, exports, and CLIs (without installing):

```bash
for c in kubectl oc helm argocd flux aws gcloud az terraform terragrunt pulumi \
         promtool amtool pup datadog-ci newrelic sentry-cli pd gh glab jq; do
  command -v "$c" >/dev/null && echo "HAVE $c"
done
```

Confirm live identity/context and locate service repos, IaC/deploy repos, CI workflows, runbooks, architecture docs, and org PRR templates. Summarize available vs. missing capabilities across **Orchestration/runtime**, **Cloud/stateful infra**, **IaC & deploy pipeline**, **Source code**, **Observability & alerting**, **Paging & incidents**, and **Docs & runbooks**, noting what each gap limits.

## Step 1 — Scope and Service Profile

Resolve and state in one short block:
- **Target service / change** (ask if missing).
- **Review trigger:** new launch, tier promotion, architecture migration, peak traffic event, or periodic review.
- **Environment(s):** verified staging/pre-prod/prod targets (never default to prod unconfirmed).
- **Criticality / tier** and **failure impact:** ask if unclear; otherwise state assumed tier/impact visibly for owner confirmation.
- **Org PRR template:** existing template if found, else Step 2 domains.

## Step 2 — Checks by Domain

Fan out independent read-only domain groups via `sre-collector` (with `../sre-mode/worker-contract.md` kickoff; sequentially if unavailable): availability + scaling, dependencies + code, data durability + deploy pipeline, observability + operability/runbooks. Verify live state against IaC where both exist.

### 2a. Availability, redundancy, and graceful degradation
- **Zone/host redundancy:** multi-AZ replicas (`topologySpreadConstraints`, pod anti-affinity, Multi-AZ DBs/caches/LBs); hunt hidden SPOFs (single NAT gateway, single-AZ PV, singleton leader with slow lease).
- **Disruption protection:** `PodDisruptionBudget` on HA workloads. *Trap:* `minAvailable: 1` (or `100%`) on a 1-replica workload, or `minAvailable == replicas`, blocks voluntary drains and cluster upgrades.
- **Health probes:** separate `startupProbe`, `readinessProbe`, and `livenessProbe`. *Trap:* `livenessProbe` calling a downstream DB or third-party API triggers restart storms on dependency blips.
- **Graceful shutdown:** `terminationGracePeriodSeconds` > max in-flight duration; `preStop` delay (or proven endpoint propagation); `SIGTERM` handling draining requests/jobs cleanly.

### 2b. Scaling, capacity, and limits
- **Compute sizing & QoS:** CPU/memory requests on every container; memory limit == request (or justified OOM risk); evaluate CPU limits for CFS throttling. For live workloads with ≥ 14d history, recommend `right-size`.
- **Autoscaling:** HPA/KEDA/ASG `minReplicas` (≥ 2 for HA), `maxReplicas`, verified scaling metrics (returning data), stabilization/cooldowns, and cluster/nodegroup capacity to schedule `maxReplicas`. *Trap:* scaling on CPU when threads, queue depth, or memory is the bottleneck.
- **Connection & quota math:** check `maxReplicas × pool_size_per_instance` against downstream DB `max_connections`, cache connections, and API rate limits; check VPC/subnet IP headroom for surge, queue retention, and disk growth.

### 2c. Dependencies and failure isolation
- **Dependency inventory:** list all sync/async dependencies and classify **hard** vs. **soft**.
- **Timeouts:** explicit connect and read/request timeouts on every outbound client (HTTP, gRPC, DB, cache)—never leave infinite/60s+ SDK defaults.
- **Retries & backoff:** bounded retries, exponential backoff + jitter, retryable/idempotent operations only. *Trap:* stacked retries across hops multiply brownout load (`3 × 3 × 3 = 27×`).
- **Isolation & degradation:** circuit breakers, bulkheads/concurrency caps, inbound load shedding/rate limits, verified fallback for soft dependencies.

### 2d. Data durability, backups, and recovery *(N/A if purely stateless)*
- **Backups & PITR:** automated backups, retention matching RPO, PITR enabled, deletion protection on prod DBs/critical buckets, cross-region copy if required.
- **Restore verification:** check recorded restore/failover tests and measured duration vs. RPO/RTO. Untested backups are **configured, unverified**.
- **Schema compatibility:** expand-and-contract migrations so old and new versions coexist across rollouts and rollbacks; safe path for lock-taking DDL.

### 2e. Deployment safety and rollback
- **Rollout strategy:** rolling (`maxUnavailable: 0` or bounded), canary, or blue/green with health gates and soak time.
- **Rollback path:** verify mechanism (GitOps revert, `helm rollback`, image pin, traffic shift), speed, and config/schema revert compatibility.
- **Pipeline & artifact hygiene:** CI tests before deploy, IaC plan review, protected default branch, immutable image tags/digests (never `:latest`), staging parity.
- **Blast-radius controls:** feature flags for risky behavior; independent deployability (no hidden lockstep deploys).

### 2f. Observability, SLOs, and alerting
- **Golden signals:** RED at service boundary + USE for compute/pools/queues/storage; confirm metrics return data.
- **SLIs & SLOs:** defined user-facing SLI/SLO with error budget (flag absence for tier-1/2).
- **Alerting & routing:** paging alerts on user-facing symptoms/SLO burn and critical finite limits (disk, DB connections, queue age, cert expiry), verified to route to a staffed on-call schedule.
- **Debugging telemetry:** structured logs with trace/request IDs, sane log level (no prod `DEBUG` firehose), tracing propagation, working dashboard linked from runbooks.

### 2g. Operability, ownership, and incident readiness
- **Ownership:** named owning team, active on-call rotation, escalation path.
- **Runbooks:** every paging alert links to a reachable runbook (triage, dashboards, rollback, failover/scaling, dependency contacts); spot-check that commands/namespaces/links still match live reality.
- **Responder access:** on-call can read telemetry and execute rollbacks/mitigations without cross-team tickets.
- **Prior lessons:** check past incidents/postmortems on this service or sibling services for recurring failure modes.

### 2h. Security boundary check
Do not duplicate `harden`. Flag only launch-blocking reliability/security overlaps encountered (non-auto-renewing TLS certs, unrotatable static credentials, unintended public exposure on internal services) and note whether `harden` is recommended.

## Step 3 — Verify, Calibrate, and Rank

1. **Verify compensating controls** (async queue buffering, mesh-enforced timeouts, upstream gateway rate limits); downgrade/drop covered findings with citations.
2. **Flag IaC vs. live drift** explicitly.
3. **Rank calibrated to tier:**
   - **Blocker:** high risk of outage, data loss, cascading failure, or inability to detect/recover (e.g., single-AZ DB with no backups; broken paging route; no rollback path; liveness hitting DB; `maxReplicas × pool > max_connections`; single replica for tier-1).
   - **Pre-launch risk:** material resilience/recovery gap requiring fix or explicit owner risk acceptance (untested backups, missing/drain-blocking PDB, missing non-critical timeouts, no `preStop`/graceful shutdown, missing runbook or SLO).
   - **Follow-up:** worthwhile post-launch hardening.
   - **Verified / Ready:** control confirmed appropriate for tier.
4. **Overall readiness verdict:** `Ready` (zero Blockers, zero unaccepted Pre-launch risks, critical domains checked) | `Ready with conditions` (zero Blockers, explicit risk acceptance/fixes needed) | `Not ready` (≥ 1 Blocker) | `Insufficient evidence` (core domains uninspected).
5. For tier-1 launches, run `../interrogate/SKILL.md` to challenge the readiness verdict and hunt hidden SPOFs.

## Step 4 — Report

Rank **Blockers → Pre-launch risks → Follow-ups**, then blast radius:

```markdown
## Scope and service profile
<service/change, trigger, env(s), tier, failure impact, IaC/repos, live contexts, tools, date UTC>

## Readiness verdict
<Ready | Ready with conditions | Not ready | Insufficient evidence>
<2–4 sentences: top blockers/conditions and single highest-impact fix>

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

## Verified / working well
<confirmed safeguards with brief evidence>

## Needs owner confirmation / risk acceptance
<assumed tier/impact, untested backups/failover, items needing sign-off>

## Not checked / gaps
<uninspected domains/envs, missing live checks, recommended companion reviews>
```
