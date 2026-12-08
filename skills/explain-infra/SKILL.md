---
name: explain-infra
description: >
  Trace how an infrastructure subsystem, traffic path, auth flow, or data pipeline actually
  works AND why it was built that way: combines live routing/cluster/cloud state, IaC/GitOps
  definitions, and git/PR/incident history into a concise verified walkthrough with a Mermaid
  topology diagram, citing exact file:line and live objects. Use for /explain-infra, "how
  does traffic reach X", "trace this request path", "why is this terraform module/ingress
  built like this", or onboarding onto an unfamiliar service. Read-only.
compatibility: Requires an agent with read access to IaC/service repos, git history, or live infrastructure through files, APIs, CLIs, or connectors. No specific cloud, shell, or subagent support is required.
---

# Explain Infra (`how` + `why`)

Explain both **how** an infrastructure path or subsystem actually works (from IaC + live state) and **why** it is shaped that way (from git commits, PR discussions, ADRs, and postmortems—never guessed from config alone). Strictly read-only.

Follow `../sre-mode/SKILL.md` (especially **Verify Live State**, **Claims Are Not Evidence**, and **Empty Is Not Clean**). Load `../../references/aws.md`, `../../references/kubernetes.md`, and `../../references/iac-gitops.md` only for detected tools.

## Skill-Specific Rules

1. **Trace real boundaries, never guess hops.** Every hop in a traffic, data, or identity flow must cite a `file:line`, rendered manifest, or live API object. Mark any uninspected hop `[Unverified]`.
2. **Answer "why" from the record, not imagination.** Pull rationale from `git log -S` / `git blame`, PR descriptions, ADRs, `docs/`, and past postmortems. Clearly separate what the record states (`Verified from record`) from your own reasoning (`Inferred`) and explicitly state what the record does not answer.
3. **Flag IaC vs. live discrepancies encountered.** If live routing, security groups, or cluster manifests differ from IaC along the traced path, call it out immediately (and point to `drift`).
4. **Redact secrets, tokens, and internal credentials.** Keep hostnames/IDs local to the session; never paste secrets or PII.

## Step 1 — Frame the Question

Restate the exact boundary being traced:
- **Entry point → destination** (e.g., `DNS/CDN → LB/Ingress/Gateway → Service/Mesh → Pods → DB/Queue/External API`), or the specific module/control plane/IAM trust chain.
- **Environment** (confirm target env; never assume prod).
- **Depth:** `how` only, `why` only, or both (default: both when history is accessible).

## Step 2 — Trace How It Works (IaC + Live)

Fan out read-only `sre-collector` lanes when spanning multiple layers (edge/DNS/LB, Kubernetes/mesh, cloud data/IAM, git/PR history) using `../sre-mode/worker-contract.md` kickoff:

1. **Follow the real wiring end-to-end:**
   - **Edge & network:** DNS records, CDN/WAF, load balancer listeners/target groups, VPC subnets/NAT/peering/security groups.
   - **Orchestration & routing:** Ingress/Gateway/HTTPRoute, Service selectors, service mesh (VirtualService, PeerAuthentication, Envoy filters), Deployment/HPA/PDB.
   - **Identity & config:** IAM roles/trust policies, workload identity bindings, ConfigMap/Secret references (names only, never values), environment variables.
   - **Stateful & async hops:** DB endpoints/proxies (PgBouncer/RDS Proxy), caches, queues/topics, outbound third-party calls.
2. **Verify declared vs. live** at critical hops (listener rules, active endpoints, effective SG/NetworkPolicy, deployed image/chart revision).

## Step 3 — Trace Why It Was Built This Way

1. Run targeted `git log` on the key files/modules (introducing commit + major later changes) and inspect linked PRs, ADRs, runbooks, and postmortems.
2. Note constraints that shaped the design (past outages, cloud limits, compliance rules, legacy migrations, temporary workarounds that became permanent).
3. Explicitly list what the historical record does **not** explain.

## Step 4 — Present the Walkthrough

Keep prose tight and scannable; build understanding visually with a verified Mermaid diagram (`flowchart LR` or `sequenceDiagram`, quoting labels with special characters):

```markdown
## Overview
<2–4 sentences: what this subsystem does, the environment inspected, and evidence basis (Live + IaC / IaC only)>

## Topology / Flow
```mermaid
flowchart LR
  ...
```
<every node/edge grounded in citations below; unverified hops marked [Unverified]>

## Hop-by-Hop Breakdown
| # | Hop | Owning IaC / Config (`file:line`) | Live State | Key Settings / Failure Mode |
|---|---|---|---|---|

## Why It's Shaped This Way
- **From the record (`Verified`):** <commit/PR/ADR/postmortem citations>
- **Inferred:** <clearly labeled reasoning>
- **Not answered by the record:** <gaps>

## Gotchas & Drift Spotted
<non-obvious coupling, hidden SPOFs, IaC vs. live mismatches, or stale workarounds>

## Not Checked / Gaps
<uninspected repos, offline live APIs, missing PR/ticket history>
```
