---
name: drift
description: >
  Audits infrastructure and configuration drift by comparing declared state (Terraform/
  OpenTofu, Pulumi, CloudFormation, Helm, Kustomize, Argo CD, Flux, Kubernetes manifests)
  against live cloud and cluster resources. Filters out expected provider and controller noise,
  correlates real drift with audit logs, deploy history, and recent incidents to determine
  who changed what and why, and classifies items by risk—highlighting revert hazards (live
  incident fixes missing from IaC), pending destructive replacements, security regressions,
  paused GitOps reconcilers, and unmanaged resources—with a recommended reconciliation
  direction for each. Tool- and cloud-agnostic. Use for "check for drift in prod", "what
  drifted from Terraform", "why is Argo CD OutOfSync", "find manual changes before we apply".
  Read-only.
compatibility: Requires an agent with read access to IaC or GitOps definitions and live cloud or cluster state through files, APIs, CLIs, or connectors. No specific cloud, IaC tool, shell, MCP server, or subagent support is required.
---

# Infrastructure & Configuration Drift Audit

Compare declared IaC/GitOps state against live cloud and cluster resources, filter expected noise, trace how real drift happened, and recommend safe reconciliation—separating **revert hazards** (live fixes that a blind apply would undo) from unwanted divergence. Strictly read-only: never apply IaC, refresh/mutate state, import resources, or sync GitOps apps.

Follow `../sre-mode/SKILL.md` (especially **Drift Is Often a Live Fix**, **Empty Is Not Clean**, **Verify Live State**, and **Calibrate to Blast Radius**). Load `../../references/iac-gitops.md`, `../../references/kubernetes.md`, and `../../references/aws.md` only for detected tools.

## Skill-Specific Rules

1. **Zero side-effect diffing.** Use non-locking, read-only modes (`terraform plan -refresh-only -lock=false`, `argocd app diff`, `kubectl diff`). If a command requires a state lock, runs `terraform init`, or triggers an async cloud drift job (e.g., CloudFormation `detect-stack-drift`), ask first or fall back to read-only cloud `describe-*` APIs.
2. **Confirm baseline ref and workspace.** Never diff a dirty local checkout, wrong git branch, or wrong Terraform workspace silently—confirm git commit/branch, clean status, workspace, and live account/cluster first.
3. **Never dump secrets or raw Terraform state.** Report drifted attribute names and sensitivity markers without printing values.
4. **Role-based attribution.** Identify audit-log actors by role or principal type ("break-glass admin role", "CI role", "IAM user via console") rather than naming employees unless an audit trail is requested.
5. **Never invent diffs or origins.** Cite declared (`file:line` or state path) and live values; write `origin unknown` when logs/incidents don't establish origin.

## Step 0 — Discover Toolbox

Reuse session discovery or `sre-stack` if loaded; otherwise check MCPs, exports, and CLIs (without installing):

```bash
for c in terraform tofu terragrunt pulumi aws gcloud az kubectl oc helm \
         argocd flux kustomize driftctl gh glab jq; do
  command -v "$c" >/dev/null && echo "HAVE $c"
done
```

Confirm live identity/context, locate IaC/GitOps roots, and record `git rev-parse --short HEAD`, branch, and `git status --porcelain`. Summarize available vs. missing capabilities across **IaC/GitOps source**, **Diff/plan engines**, **Live state APIs**, **Audit & event logs**, and **Change & incident context**, noting what each gap costs.

## Step 1 — Scope and Source Mapping

Resolve and state in one short block:
- **Target:** account/project/subscription, region(s), cluster(s), namespace(s), workspace(s), or GitOps app(s) (ask if ambiguous; never default to prod).
- **Declared baseline:** exact repo, branch/tag/commit, and workspace/overlay; if the local tree has uncommitted edits, compare against the committed deployed ref (or confirm explicitly).
- **Drift types in scope:** live attribute drift, pending unapplied IaC commits, paused GitOps/CI automation, and unmanaged/orphaned resources.

## Step 2 — Detect Drift by Layer

Fan out independent read-only lanes via `sre-collector` (with `../sre-mode/worker-contract.md` kickoff; sequentially if unavailable): IaC/state diff, GitOps/cluster diff, unmanaged resource scan, and audit logs + recent incident history. Run only applicable layers.

### 2a. IaC vs. live cloud (Terraform / OpenTofu / Pulumi / CloudFormation)
- Separate **live-vs-state drift** (`terraform plan -refresh-only -lock=false -no-color`) from **code-vs-live pending changes** (`terraform plan -lock=false -no-color`).
- **Hunt hidden drift:** search IaC for `lifecycle { ignore_changes = [...] }` (especially `all`, `instance_type`, `desired_capacity`, `ingress`, `egress`, `image`) and spot-check live values on security/capacity-critical fields.
- **CloudFormation:** read existing drift results (`describe-stack-resource-drifts`); ask before triggering a new async `detect-stack-drift`.
- **Shadow & orphaned resources:** compare live resources against state or management tags (`ManagedBy`, `terraform`, stack tags) to surface manually created shadow infra and out-of-band deletions.

### 2b. GitOps and Kubernetes (Argo CD / Flux / Helm / Kustomize)
- Check reconciliation health first: Argo CD apps with `autoSync: false` or `OutOfSync`, Flux `SUSPENDED=True`, stuck pipelines.
- Inspect `argocd app diff`, `flux diff`, or `kubectl diff -f <rendered>` (checking RBAC first).
- Compare deployed chart/overlay revisions (`helm list -A`, Argo `targetRevision` vs. `sync.revision`) against default branch.
- Spot manual live overrides: unexpected `replicas` without an HPA, manual ConfigMap/Secret edits, `kubectl edit` timestamps, leftover debug pods/sidecars.

### 2c. Cross-environment or sibling drift *(only when requested)*
When comparing e.g. staging vs. prod or cluster A vs. B, diff rendered manifests, tfvars, DB parameter groups, chart versions, and live settings—separating intentional env differences (sizes, replicas, domains) from unexpected divergence (engine versions, flags, timeouts, security controls).

## Step 3 — Filter Noise, Trace Origin, and Classify

### 3a. Filter expected noise (and count it)
Exclude and summarize by count: K8s metadata/status (`resourceVersion`, `uid`, `generation`, `creationTimestamp`, `managedFields`, `status`), HPA/KEDA-owned `spec.replicas`, admission defaults, and read-only cloud fields (`etag`, `last_modified`). **Never filter** security rules, IAM/RBAC, encryption, backups, deletion protection, instance sizes/tiers, DB parameters, non-HPA replicas, timeouts, or resource limits.

### 3b. Trace origin (who, when, why)
Correlate modification timestamps with cloud/K8s audit logs (principal role + user agent: console, CLI, Terraform, controller) and recent incident channels/paging/git logs. A manual change during an incident window is almost certainly an **unbackported mitigation**. Classify origin: `Incident mitigation` | `Manual out-of-band change` | `Stalled / paused GitOps or CI` | `External controller mutation` | `Provider default change` | `Origin unknown`.

### 3c. Classify risk and reconciliation direction

| Severity | Criteria | Typical examples |
|---|---|---|
| **Critical — Revert hazard** | Live state holds a fix, capacity increase, or security restriction missing from IaC; applying IaC would break prod or weaken security | Incident scale-up or raised DB/pool limit not in IaC; emergency SG/WAF block; patched image running live while IaC points old |
| **Critical — Security regression** | Live state is less secure than declared IaC | Opened `0.0.0.0/0` SG rule, disabled encryption/CloudTrail, widened IAM/RBAC, public bucket override |
| **High — Destructive change pending** | Next IaC apply would destroy/recreate a stateful or critical resource | Immutable attribute drift forcing DB/VPC/subnet/nodegroup/LB replacement (`-/+`) |
| **High — Reliability / paused sync** | Live reliability settings diverge or reconciliation is halted | Auto-sync off / Flux suspended; downgraded Multi-AZ, backup retention, or PDB; stale unapplied critical commits |
| **Medium — Unmanaged / orphaned** | Resources outside IaC or deleted live | Shadow buckets/roles/instances; resources in state deleted out of band |
| **Low — Cosmetic / hygiene** | Non-functional divergence | Tags, descriptions, ordering, minor annotations |

Assign **one reconciliation direction** per item: **Backport to IaC** (live is desired) | **Reconcile live to IaC** (IaC is desired; live was accidental/regression) | **Import or decommission** (unmanaged/orphaned) | **Delegate / ignore intentionally** (external controller owns field) | **Needs owner confirmation** (origin/intent unknown—never guess).

For high-risk workspaces, run `../interrogate/SKILL.md` on any **Reconcile live to IaC** item to confirm it will not revert an undocumented fix.

## Step 4 — Report

Rank by **blast radius of an accidental apply first** (revert hazards and pending destructive replacements → security regressions → paused automation/reliability → unmanaged/cosmetic). Never recommend `apply` or `sync` on a workspace/app without listing every revert hazard and `-/+` replacement in that blast radius first:

```markdown
## Scope
<target account/project/cluster/ns, IaC roots/workspaces/apps, git ref + dirty status, live identity, tools, audit lookback, date UTC>

## Summary
<N substantive items: X revert hazards, Y security regressions, Z destructive pending, W other;
 P paused reconcilers; U unmanaged/orphaned; F noise items filtered>

## Act first: revert hazards and destructive pending changes
<items where applying/syncing now would cause outage, data loss, or security regression + safe sequence>

## Drift inventory
| # | Severity | Layer | Resource | Attribute | Declared (IaC) | Live | Origin / when (UTC) | Recommended direction | Where to change |
|---|---|---|---|---|---|---|---|---|---|

## Paused or suspended automation
<Argo CD auto-sync off, Flux suspended, stuck pipelines, since when>

## Unmanaged and orphaned resources
<shadow live resources or state-only orphans>

## Filtered noise summary
<counts by category + any `ignore_changes` on sensitive attributes>

## Needs owner confirmation
<items whose origin/intent could not be verified>

## Not checked / gaps
<skipped workspaces, non-read-only commands avoided, missing audit retention/access>
```
