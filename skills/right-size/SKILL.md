---
name: right-size
description: >
  Finds over- and under-provisioned infrastructure (VMs/EC2, autoscaling groups, managed
  databases like RDS/Aurora/Cloud SQL, caches like ElastiCache/Redis, search/streaming
  clusters, Kubernetes nodes and pod requests/limits) by comparing real utilization over a
  representative lookback against provisioned capacity, then recommends a better-fitting
  instance type or size with verified specs, price delta, and risks. Tool- and
  cloud-agnostic: uses whatever is available (aws/gcloud/az, CloudWatch, Datadog,
  Prometheus, kubectl, cloud-native recommenders, IaC repos). Use for "is X oversized",
  "right-size our RDS instances", "which EC2s are underused", "what instance type should Y
  be", "are these pods' requests too high". Read-only.
compatibility: Requires an agent with read access to capacity specifications and historical utilization through files, APIs, CLIs, or connectors. No specific cloud, shell, MCP server, or subagent support is required.
---

# Right-Size

Measure real utilization over a representative lookback, compare against provisioned capacity and coupled limits, and recommend better-fitting instance types or sizes backed by retrieved numbers, verified specs, and prices. Strictly read-only: never resize, scale, reboot, or edit IaC.

Follow `../sre-mode/SKILL.md` (especially **Peaks and Constraints Over Averages**, **Backtest Before Proposing Numbers**, **Empty Is Not Clean**, **Claims Are Not Evidence**, and **IaC Is the Source of Truth**). Load `../../references/aws.md`, `../../references/kubernetes.md`, and `../../references/observability.md` only for detected tools.

## Skill-Specific Rules

1. **Never invent specs, prices, or names.** vCPU, memory, network/EBS limits, and prices come from provider APIs, retrieved docs, or user records. If unavailable, write `price not retrieved`—never estimate from memory. For on-prem/custom capacity, report capacity changes and mark financial savings unverified if no cost data exists.
2. **Minimum history:** default **30 days** (minimum 14) to capture weekly cycles and month-end jobs. Ask about seasonal peaks outside the window. Less than 14 days → `insufficient data`.
3. **Empty is not zero.** Unmeasured memory (e.g., EC2 without a memory agent) is `not measured`; never downsize on CPU alone when memory is unknown.
4. **Every dimension counts.** Verify CPU, memory, CPU credits, network bandwidth, storage IOPS/throughput, and size-derived connection limits together.

## Step 0 — Discover Toolbox

Reuse session discovery or `sre-stack` if loaded; otherwise check MCPs, exports, and CLIs (without installing):

```bash
for c in aws gcloud az kubectl oc terraform terragrunt pulumi pup datadog-ci promtool \
         infracost jq gh glab; do
  command -v "$c" >/dev/null && echo "HAVE $c"
done
```

Confirm live identity/context and locate IaC (`grep -rl "instance_class\|instance_type\|node_type\|machine_type"`). Summarize available vs. missing capabilities across **Inventory**, **Utilization metrics**, **Type specs**, **Prices**, **Native recommender**, and **Commitments (RI/SP/CUD)**. **If neither live metrics nor a historical export is available, stop and say so**—right-sizing without utilization data is guessing.

## Step 1 — Scope and Inventory

Resolve resource kinds, account/project/subscription, region(s), environment, and filters (never default to prod, active account, or every resource kind). For a single named resource, skip broad inventory.

Record per resource: ID/name, kind, current type/size, region/AZ, tags (service, env, owner), and HA topology. **Group, then sample:** size ASGs, nodegroups, and replica sets as groups; in large fleets, rank by cost (`price × count`) and analyze the top items first, stating how many were skipped.

## Step 2 — Measure Utilization

Fan out independent read-only lanes per resource kind (VMs, DBs, caches, Kubernetes) via `sre-collector` (with `../sre-mode/worker-contract.md` kickoff; sequentially if unavailable) returning raw p95/p99/max numbers and coverage in days with no verdicts.

Measure **p95, p99, and max** (mean for context only) at **≤ 5-minute resolution**. Normalize units (cores vs. %, bytes vs. %, free vs. used, OS cache/reclaimable memory) before comparing; never average percentiles or treat hourly-average percentiles as raw percentiles.

| Kind | Candidate signals (verify existence) | Binding-constraint hints |
|---|---|---|
| VM / EC2 | CPU %, memory % (agent), network vs. type limit, EBS IOPS/throughput vs. limit | T-family: `CPUCreditBalance` / `CPUSurplusCreditsCharged` near zero = under-provisioned |
| RDS / Aurora / Cloud SQL | `CPUUtilization`, `FreeableMemory`, `SwapUsage`, `DatabaseConnections`, Read/Write IOPS & latency, `DiskQueueDepth`, network; Aurora `BufferCacheHitRatio` | Low freeable mem/swap = memory-bound; falling cache hit = working set doesn't fit; connections near `max_connections` |
| ElastiCache / Redis / Memcached | `EngineCPUUtilization` (Redis is mostly single-threaded—use this, not host CPU), `DatabaseMemoryUsagePercentage`, `Evictions`, `CurrConnections`, network, `ReplicationLag` | Harmful `Evictions > 0` = memory under-provisioned |
| Search / streaming (OpenSearch, MSK/Kafka) | CPU, JVM heap pressure, disk %, request/produce latency, shard/partition counts | Disk and JVM heap bind before CPU |
| Kubernetes nodes | Allocatable vs. requested (bin-packing), actual usage vs. allocatable, pending pods, node count | Low requested % = fragmentation/too-large node; low usage + high requested = over-requested pods |
| Kubernetes workloads | CPU usage rate, memory working set, CPU throttling, OOMKills, HPA range vs. requests/limits | Requests drive node cost; size memory to peak working set, CPU to p95 watching throttling |

Use `kubectl top` only as a point-in-time sanity check, never for a verdict. Pull **native recommender** opinions (AWS Compute Optimizer, GCP Recommender, Azure Advisor) as evidence—not truth—and explicitly state where you agree or disagree and why.

## Step 3 — Classify

State default thresholds (user-overridable); check data sufficiency first:

| Verdict | Condition (over full lookback) |
|---|---|
| **Insufficient data** | < 14 days of data, or binding dimension (usually memory) not measured *(still flag directly observed OOM/saturation events separately without a sizing recommendation)* |
| **Under-provisioned candidate** | p95 CPU > 75%, peak memory > 85%, or saturation (credit exhaustion, OOMKills, harmful evictions, sustained throttling, growing disk latency/queue) |
| **Over-provisioned candidate** | p99 CPU < 30%, peak memory < 50%, no observed saturation (candidate must still pass Step 4) |
| **Right-sized within observed scope** | Adequate evidence, no bottleneck, no smaller candidate passes Step 4 |

Pick family from the **binding dimension**: CPU binds → compute (`c`); memory binds → memory (`r`, `x`); balanced → general purpose (`m`); spiky with low baseline → burstable (`t`) *only* if credit math works (avoid for DBs and latency-sensitive services).

## Step 4 — Pick a Candidate and Verify It

For each sufficient-data candidate, evaluate **one recommendation and at most one alternative** (none for `insufficient data`; report explicitly if nothing passes):

1. **Size:** for capacity-proportional dimensions, compute `projected_utilization = observed_utilization × current_capacity / candidate_capacity` using matched statistics (p99 → projected p99). Default ≥ **30% headroom** at p99 (`projected p99 ≤ 70%`), checking observed max, failover, and burst separately. Validate non-linear dimensions (caches, IOPS, network baselines) from specs; treat CPU-generation swaps as approximate unless benchmarked.
2. **Generation & architecture:** prefer current generation of same family; recommend ARM/Graviton only with verified compatibility (multi-arch images, supported DB engine, no x86-only binaries), else label `possible, needs compatibility check`.
3. **Verify specs & availability** in the target region/AZs/engine via provider APIs (do not infer managed-DB specs from similarly named VMs).
4. **Price both** (current vs. candidate) matching region, OS/engine, deployment option, and tenancy (note 730h/mo as a comparison assumption, not an invoice forecast; distinguish list delta from realizable savings).

**Constraints to check before recommending:**
- **Commitments (RI / Savings Plans / CUD):** family changes can strand commitments; check coverage and call it out.
- **HA & failover:** Multi-AZ standbys, promotable replicas, and DR copies are sized for failover load, not idle traffic—never call them oversized for being idle.
- **Size-coupled limits:** DB `max_connections`, network/EBS baselines, cache reserved memory + replication buffers.
- **Autoscaled groups:** evaluate tuning ASG/HPA `min`/`max`/target when lower-risk than changing instance type.
- **Downtime:** resizing single-AZ DBs or non-cluster-mode caches usually requires failover or outage—note impact without choosing the change window.

## Step 5 — Report

Rank by **risk first (under-provisioned reliability risks), then largest safe savings**:

```markdown
## Scope
<accounts/projects, regions, env, kinds, lookback UTC, thresholds, tools, assumptions>

## Summary
<N resources: X over, Y under, Z right-sized, W insufficient data. Net on-demand delta: $/mo (or "prices not retrieved")>

## Recommendations
| Resource | Kind | Current | p95/p99/max CPU | Peak mem | Other binding signal | Verdict | Recommended (alt) | Projected p99 on binding dim | $/mo now → new | Risks / notes | Where to change |
|---|---|---|---|---|---|---|---|---|---|---|---|

## Under-provisioned (act first)
<reliability risks with evidence>

## Native recommender comparison
<where you agree/disagree with Compute Optimizer / Recommender / Advisor and why>

## Not checked / gaps
<unmeasured memory, skipped resources, unretrieved prices, unchecked commitments, short history>
```
