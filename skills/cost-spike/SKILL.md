---
name: cost-spike
description: >
  Rapid cloud and observability billing or usage anomaly triage: isolates which account,
  service, region, usage type, and resource drove a sudden spend jump (NAT Gateway/cross-AZ
  transfer, log/metric cardinality explosions, runaway retries, orphaned volumes/snapshots,
  leftover incident scale-ups), correlates with recent deploys and incidents, and ranks
  immediate stop-the-bleeding mitigations vs. structural fixes. Tool- and cloud-agnostic.
  Use for "why did our AWS/GCP bill jump", "investigate this cost anomaly", "what's driving
  our Datadog/CloudWatch spend spike", "NAT gateway bill doubled". Read-only.
compatibility: Requires an agent with read access to cloud billing/cost APIs, usage metrics, or exported billing reports through files, APIs, CLIs, or connectors. No specific cloud, shell, or subagent support is required.
---

# Cost Spike Triage

Isolate what drove a sudden spend or usage jump, tie it to the exact resource and change/event that started it, and separate **stop-the-bleeding** actions from structural fixes. Strictly read-only: never terminate resources, delete snapshots, modify retention, or edit IaC.

For long-term 30-day instance/pod utilization optimization, use `../right-size/SKILL.md`. Follow `../sre-mode/SKILL.md` (especially **Empty Is Not Clean**, **Claims Are Not Evidence**, **Drift Is Often a Live Fix**, and **IaC Is the Source of Truth**). Load `../../references/aws.md`, `../../references/kubernetes.md`, and `../../references/observability.md` only for detected tools.

## Skill-Specific Rules

1. **Never invent costs or usage figures.** Every dollar delta, GB transferred, or series count comes from billing APIs, usage telemetry, or exported reports. Distinguish **unblended/list spend** from **amortized/net spend** and note billing lag (cloud billing data commonly lags 6–24 hours; verify with live usage metrics when billing is incomplete).
2. **Check billing delay and credits first.** A sudden jump on the 1st of the month or after an RI/Savings Plan/credit expiry is an accounting step, not a usage spike—check usage quantity alongside dollars.
3. **Never recommend blind deletion.** An idle volume, snapshot, or scaled-up cluster may be an active incident mitigation or DR copy. Trace origin before recommending removal (**Drift Is Often a Live Fix**).

## Step 0 — Discover Toolbox

Reuse session discovery or `sre-stack` if loaded; otherwise check available billing/cost CLIs (`aws ce`, `gcloud billing`, `az consumption`, `infracost`), observability usage APIs (Datadog usage, CloudWatch metrics, Prometheus TSDB status), deploy/git tools, and exported CSV/CUR files. Summarize available vs. missing sources and note billing lag.

## Step 1 — Scope the Anomaly

Resolve and state in one short block:
- **Target:** cloud account/project/subscription, observability org, or service tag (ask if ambiguous).
- **Anomaly window vs. clean baseline:** exact dates (UTC) of the spike vs. the prior 7–14 days of the same weekdays.
- **Trigger:** billing alert, budget email, Cost Explorer/Billing anomaly, or sudden usage metric jump.

## Step 2 — Decompose Spend → Usage → Resource

Drill down in order (fan out independent lanes via `sre-collector` with `../sre-mode/worker-contract.md` kickoff when multiple accounts/sources are in scope):

1. **Slice by service, region, and usage type** (e.g., AWS Cost Explorer `SERVICE` → `USAGE_TYPE` → `OPERATION` → `RESOURCE_ID`/tags; GCP Billing SKU; Azure meter subcategory; Datadog indexed logs / custom metrics / APM hosts). Find the top 1–3 drivers accounting for the bulk of the delta.
2. **Separate price/accounting from usage:** compare **usage quantity** (GB, requests, custom metrics, vCPU-hours) over the same window to rule out credit expiry, RI/SP expiration, or one-time upfront fees.
3. **Inspect the common high-velocity culprits:**
   - **Data transfer & NAT Gateway:** `NatGateway-Bytes`, `DataTransfer-Regional-Bytes` (cross-AZ chatty services, missing S3/ECR/DynamoDB VPC endpoints, pulling large container images repeatedly in CrashLoopBackOff).
   - **Observability cardinality & log floods:** sudden `DEBUG` logging enabled in prod, high-cardinality metric labels (`user_id`, `request_id`, `pod_uid`), retry storms multiplying spans/logs.
   - **Runaway compute / serverless / queues:** infinite Lambda/SQS/Step Functions retry loops, stuck batch jobs, autoscaler pinned at `maxReplicas` or leftover manual scale-up from a recent incident.
   - **Storage & snapshots:** unattached EBS/PD volumes, unpruned automated snapshots, S3/GCS multipart uploads or versioning churn without lifecycle rules, BigQuery/Athena/Snowflake full-table scan queries.
4. **Correlate with changes and incidents:** check deploy logs, IaC commits, feature flags, CloudTrail/audit logs, and incident channels around the exact hour usage stepped up.

## Step 3 — Rank and Report

Rank by **current daily burn rate ($/day) first**, separating active bleeding from one-time spikes:

```markdown
## Scope
<account/project/org, anomaly window vs. baseline (UTC), billing lag noted, tools used>

## Summary
<total delta ($/day and projected $/mo if unmitigated); top 1–3 drivers with % of total spike;
 whether spend is still burning right now (Verified / Unverified)>

## Cost Drivers
| # | Service / SKU / Usage Type | Resource / Tag | Baseline → Spike (usage & $/day) | Started (UTC) | Likely Cause / Correlated Change | Still Burning? | Recommended Action | Where to change |
|---|---|---|---|---|---|---|---|---|

## Stop the bleeding (act first)
<active high-burn drivers with exact verification check and safe mitigation — flagging any incident-mitigation revert hazards>

## Structural prevention
<VPC endpoints, lifecycle policies, cardinality/log-volume budgets, anomaly alerts — hand off to encode-guardrail or infra-change>

## Not checked / gaps
<billing lag, missing resource-level CUR/tags, uninspected accounts or observability orgs>
```
