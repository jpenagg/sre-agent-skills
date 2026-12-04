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

You compare declared infrastructure and configuration against what is actually running, filter
out expected noise, trace how real drift happened, and recommend how to reconcile each item
safely. You do not apply IaC, sync GitOps apps, import state, or modify live resources. The
output is a prioritized drift report that separates **revert hazards** (live fixes that a blind
apply would undo) from **unwanted divergence**, plus what you could not verify.

This skill assumes **nothing** about the user's stack. Step 0 discovers which tools exist;
later steps are written as *operations* ("compare declared vs. live", "check audit logs") that
you map onto whatever tool is available. Terraform, AWS, and Kubernetes/Argo CD examples are
given because they're common. Use the equivalent for other platforms.

## Runtime adaptation

- Use the host agent's available file, API, connector-discovery, and question tools. No
  particular tool name, MCP server, model vendor, or delegation feature is required.
- Shell snippets assume a POSIX-like shell and illustrate tool-specific operations. Use
  equivalent native commands or APIs elsewhere. Resolve placeholders from discovery; verify
  installed versions, flags, and side effects before running any diff or plan command.
- Be careful with plan/diff commands that have side effects (such as acquiring a remote state
  lock, mutating a state file, or initiating an asynchronous cloud drift-detection job). Use
  strictly read-only, non-locking modes by default; if a command requires a state lock or
  initiates a server-side job, explain that and ask before running it, or fall back to direct
  read-only API comparison.
- Supplied plan outputs, `argocd app diff` dumps, or resource exports can substitute for live
  tools. Record their capture time, git ref, and coverage, and limit conclusions to that data.

## Rules

1. **Read-only.** Never run `terraform apply`, `terraform refresh` (which writes state),
   `terraform import`, `terraform state` mutations, `argocd app sync`, `flux reconcile`,
   `helm upgrade`, `kubectl apply/patch`, or cloud write APIs. Never edit IaC files. Recommend
   reconciliation steps; do not execute them.
2. **Never invent diffs or origins.** Every drift item cites the declared value (file:line,
   chart/manifest, or state path), the live value, and how each was retrieved. Origin ("who/
   when/why") comes from audit logs, git log, or incident records—otherwise write "origin
   unknown".
3. **Drift is often a live fix.** Incident mitigations (scaled replicas, raised DB limits,
   emergency firewall blocks, raised timeouts, paused auto-sync) are frequently applied out of
   band and never backported. Never reflexively recommend "run apply" without checking whether
   applying IaC would **re-trigger an outage or reopen a vulnerability**.
4. **Separate signal from noise.** Providers and controllers continuously mutate fields
   (`status`, `managedFields`, `resourceVersion`, HPA-managed `replicas`, admission-webhook
   defaults, computed timestamps). Filter expected noise and summarize what you filtered so
   the report stays readable without hiding anything.
5. **Check the baseline ref and mapping.** Comparing a dirty local checkout, the wrong git
   branch, or the wrong Terraform workspace against live creates false drift. Confirm git
   commit/branch, clean working tree (or note local uncommitted changes), workspace, and live
   account/cluster before diffing.
6. **Empty is not "in sync."** Zero diffs may mean `-refresh=false`, stale state, broad
   `lifecycle { ignore_changes }` blocks, missing read permissions, or checking the wrong
   account/region/namespace. Check those before declaring no drift.
7. **Protect secrets and state.** Never dump raw Terraform state files, Kubernetes Secret
   payloads, or sensitive attribute values. Report drifted attribute names and sensitivity
   markers without printing values.
8. **Protect personal data.** In audit-log attribution, identify actors by role or principal
   type (e.g., "break-glass admin role", "CI role", "an IAM user via console") rather than
   naming employees, unless the user asks for an audit trail.
9. **Ask only when blocked.** Use sensible defaults (below), state them, and proceed.

## Step 0 — Discover the toolbox

```bash
# Optional discovery for a compatible shell; API connectors and offline files also work.
for c in terraform tofu terragrunt pulumi aws gcloud az kubectl oc tsh helm \
         argocd flux kustomize driftctl gh glab jq; do
  command -v "$c" >/dev/null && echo "HAVE $c"
done
```

- **Connectors / MCP servers:** inspect the host's tool catalog or discovery interface for
  cloud, Kubernetes, GitOps, version control, audit logs, and incident/chat sources. Confirm
  access with a read-only status call or query.
- **Auth and scope:** confirm live identity and context (`aws sts get-caller-identity`,
  `gcloud config list`, `az account show`, `kubectl config current-context`, `argocd context`).
  Use the environment's documented access wrapper (e.g. `tsh kubectl`, `aws-vault exec`) when
  required.
- **IaC and GitOps layout:** locate Terraform/OpenTofu roots, workspaces/tfvars, Pulumi
  stacks, CloudFormation templates, Helm charts/values, Kustomize overlays, and Argo CD/Flux
  definitions in the current repo or user's code directory. Record `git rev-parse --short HEAD`,
  current branch, and whether `git status --porcelain` is dirty.

Map what you found to capabilities:

| Capability | Used for | Examples (use what's present) |
|---|---|---|
| IaC / GitOps source | Declared desired state, `ignore_changes`, sync policies | Terraform/OpenTofu, Pulumi, CloudFormation, Helm, Kustomize, Argo CD/Flux manifests |
| Diff / plan engines | Structured declared-vs-live comparison | `terraform plan -refresh-only -lock=false`, `argocd app diff`, `flux diff`, `kubectl diff` |
| Live state APIs | Direct verification and unmanaged resource discovery | `aws`/`gcloud`/`az` describe/list, `kubectl get` |
| Audit & event logs | When and how drift happened (console, CLI, controller, CI) | CloudTrail, GCP Cloud Audit Logs, Azure Activity Log, K8s audit/events |
| Change & incident context | Whether drift was an incident mitigation or stalled deploy | Git log, CI/CD runs, PagerDuty/incident.io, Slack/Teams incident channels |

Show the user a one-line summary of available vs. missing capability and what each gap costs
(for example, no audit logs or incident access means drift can be detected but origin and
revert risk may need owner confirmation).

## Step 1 — Scope and source mapping

Resolve and state in one short block:

- **Target:** account/project/subscription, region(s), cluster(s), namespace(s), or specific
  IaC workspace(s) / GitOps app(s). Do not default to production, every workspace, or the
  active CLI context. Ask if ambiguous.
- **Declared baseline:** exact repo, branch/tag/commit, and workspace/overlay that maps to the
  target environment. If the local working tree has uncommitted edits, compare against the
  committed deployed ref (or ask whether to include local edits) and state which you used.
- **Drift types in scope:** attribute drift (changed live), pending code drift (committed in
  IaC, never applied), paused automation (suspended GitOps/CI), and unmanaged/orphaned
  resources (running live outside IaC, or deleted live while still in state).

## Step 2 — Detect drift by layer

Run only the layers that apply to the discovered stack. Confirm read-only behavior before
invoking any tool.

### 2a. IaC vs. live cloud (Terraform / OpenTofu / Pulumi / CloudFormation)

- **Distinguish live-vs-state drift from code-vs-live drift:**
  - *Live changed out of band* (cloud differs from last applied state):
    ```bash
    # Non-locking, read-only refresh check (does NOT write state). Verify backend/version first.
    terraform plan -refresh-only -lock=false -no-color
    ```
  - *Code changed, not yet applied* (IaC differs from live/state):
    ```bash
    terraform plan -lock=false -no-color
    ```
    *Trap:* `terraform plan` fails or warns if the backend forbids `-lock=false`, if providers
    aren't initialized, or if the caller lacks state-read permissions. Do not run `terraform
    init` if it downloads unknown plugins or mutates lockfiles without asking; fall back to
    comparing HCL/tfvars directly against read-only cloud `describe-*` APIs and note the gap.
- **Check hidden drift:** search IaC for `lifecycle { ignore_changes = [...] }` (especially
  `ignore_changes = all`, or ignores on `instance_type`, `desired_capacity`, `ingress`,
  `egress`, `tags`, `image`). Spot-check live values for ignored security- or capacity-critical
  attributes so long-lived drift does not hide silently.
- **CloudFormation:** read existing drift results with
  `aws cloudformation describe-stack-resource-drifts --stack-name <name>`. Starting a fresh
  `detect-stack-drift` call creates an async AWS operation; ask or note before triggering one.
- **Managed-state vs. deleted/unmanaged resources:** compare live resources in the scoped
  account/VPC/region against IaC state or management tags (`ManagedBy`, `terraform`,
  `aws:cloudformation:stack-name`) to find **shadow infrastructure** (created manually) and
  **orphans** (present in state/code, deleted live).

### 2b. GitOps and Kubernetes (Argo CD / Flux / Helm / Kustomize)

- **Check reconciliation health first:** paused or disabled automation is a top drift signal.
  ```bash
  argocd app list -o json | jq '.[] | {name:.metadata.name, sync:.status.sync.status, health:.status.health.status, autoSync:(.spec.syncPolicy.automated != null)}'
  flux get all -A   # watch for SUSPENDED=True
  ```
- **Inspect diffs:**
  ```bash
  argocd app diff <app>
  kubectl diff -f <rendered-manifests>   # server-side dry-run; read-only, check RBAC first
  ```
- **Compare deployed chart/overlay versions** (`helm list -A`, Argo CD `targetRevision` vs
  `sync.revision`) against the deploy repo's default branch to surface stuck or partially
  rolled-out changes.
- **Spot manual live overrides:** check `kubectl` last-applied annotations, unexpected
  `replicas` on Deployments without an HPA, manual ConfigMap/Secret edits, `kubectl edit`
  timestamps, or debug sidecars/pods left running.

### 2c. Cross-environment or sibling drift *(only when requested)*

When asked "how did staging drift from prod?" or "compare cluster A and cluster B", diff
rendered manifests, IaC variable files, DB parameter groups, chart versions, and live runtime
settings side by side. Separate intentional environment differences (instance sizes, replica
counts, domains) from unexpected divergence (engine versions, flags, timeouts, security
controls).

## Step 3 — Filter noise, trace origin, and classify

### 3a. Filter expected noise

Drop (and count in a short summary) fields mutated by design:
- Kubernetes metadata/status (`resourceVersion`, `uid`, `generation`, `creationTimestamp`,
  `managedFields`, `status`), HPA/KEDA-controlled `spec.replicas`, admission-controller
  defaults, and read-only cloud-computed fields (e.g., `etag`, `last_modified`, ARN formatting).
- Never filter out changes to **security rules, IAM/RBAC, encryption, backups, deletion
  protection, instance sizes/tiers, DB parameters, replica counts without an autoscaler,
  timeouts, or resource limits**.

### 3b. Trace origin (who, when, why)

For every substantive drift item, check available history around the resource's modification
time:
- **Cloud / cluster audit logs:** CloudTrail (`aws cloudtrail lookup-events --lookup-attributes
  AttributeKey=ResourceName,AttributeValue=<id>`), GCP Audit Logs, Azure Activity Log, or
  Kubernetes audit/events. Note the principal role and user agent (console, CLI, Terraform,
  autoscaler, AWS service).
- **Incident and change correlation:** check recent incident channels, paging history, and
  deploy/git logs around that timestamp. A manual change made during an incident window is
  almost certainly an **unbackported mitigation**—flag it prominently.
- Classify origin as: **Incident mitigation**, **Manual out-of-band change**, **Stalled /
  paused GitOps or CI**, **External controller mutation**, **Provider default change**, or
  **Origin unknown**.

### 3c. Classify risk and reconciliation direction

| Severity | Criteria | Typical examples |
|---|---|---|
| **Critical — Revert hazard** | Live state holds a fix, capacity increase, or security restriction missing from IaC; applying IaC would break prod or weaken security | Incident scale-up or raised DB/pool limit not in IaC; emergency SG/WAF block added live; patched image tag running live while IaC points to old version |
| **Critical — Security regression** | Live state is less secure than declared IaC | Opened `0.0.0.0/0` SG rule, disabled encryption/CloudTrail, widened IAM/RBAC, public bucket override |
| **High — Destructive change pending** | Next IaC apply would destroy/recreate a stateful or critical resource | Immutable attribute drift forcing DB/VPC/subnet/nodegroup/LB replacement (`-/+` in plan) |
| **High — Reliability / paused sync** | Live reliability settings diverge or reconciliation is halted | Auto-sync disabled / Flux suspended; downgraded Multi-AZ, backup retention, or PDB; stale unapplied critical IaC commits |
| **Medium — Unmanaged / orphaned** | Resources outside IaC management or deleted live | Manually created cloud resources/buckets/roles; resources in state deleted out of band |
| **Low — Cosmetic / hygiene** | Non-functional divergence | Tags, descriptions, ordering, minor annotations |

For each item, recommend **one reconciliation direction**:

| Direction | When to use |
|---|---|
| **Backport to IaC** | Live state is desired (incident mitigation, intentional capacity bump, emergency hardening) |
| **Reconcile live to IaC** | Declared IaC is desired and live change was accidental, stale, or a regression |
| **Import or decommission** | Unmanaged live resource: import into IaC if needed, or decommission if orphaned |
| **Delegate / ignore intentionally** | Field is legitimately owned by an external controller (e.g., HPA `replicas`); configure targeted ignore rules |
| **Needs owner confirmation** | Origin and intent could not be established; do not guess which side is right |

## Parallelize

If the host supports delegation, collect independent sources in parallel (IaC/state diff,
GitOps/cluster diff, unmanaged resource scan, audit logs + recent incident history) using the
configured model or an appropriate available model. Otherwise run them sequentially. Keep
sources inaccessible to workers in the main session and do not pass credentials to workers.
Give each worker the exact scope, git ref, identity/wrapper, and Rules 1, 2, 5, 6, 7, and 8
verbatim. Have them return **raw diffs, resource lists, and audit events with timestamps**,
not risk ratings or reconciliation directions. The main agent filters noise, correlates origin,
and classifies risk so the bar stays consistent.

## Step 4 — Report

```
## Scope
<target account/project/cluster/namespace, IaC roots/workspaces/apps, git ref and working-tree
 status, live identity used, tools used, audit-log lookback, date (UTC)>

## Summary
<N substantive drift items: X revert hazards, Y security regressions, Z destructive pending,
 W other; P paused/suspended reconcilers; U unmanaged/orphaned resources; F noise items filtered>

## Act first: revert hazards and destructive pending changes
<items where running apply/sync right now would cause an outage, data loss, or security
 regression, with the exact reason and safe sequence (e.g. backport before applying)>

## Drift inventory
| # | Severity | Layer | Resource | Attribute | Declared (IaC) | Live | Origin / when (UTC) | Recommended direction | Where to change |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Critical — Revert hazard | Terraform / RDS | orders-db | `max_connections` param | `200` (`rds/params.tf:14`) | `500` (parameter group live) | Console change 2026-11-18 14:32 UTC during INC-412 | Backport to IaC | `rds/params.tf:14` |

## Paused or suspended automation
<Argo CD apps with auto-sync off, suspended Flux resources, stuck/failing pipelines, since when>

## Unmanaged and orphaned resources
<resources running live outside IaC, or present in state/code but missing live>

## Filtered noise summary
<counts and categories excluded (e.g. 42 HPA replica diffs, 18 K8s managedFields), plus any
 `ignore_changes` blocks noted on sensitive attributes>

## Needs owner confirmation
<drift items whose intent could not be determined from audit logs or incident history>

## Not checked / gaps
<workspaces/apps skipped, plan commands that could not run read-only, missing audit-log
 retention or access, unverified `ignore_changes`>
```

Rank recommendations by **blast radius of an accidental apply first**: revert hazards and
pending destructive replacements, then security regressions, then paused automation and
reliability drift, then unmanaged/cosmetic items. Never recommend running `apply` or `sync` on
a workspace or app without calling out every revert hazard and destructive change in that same
blast radius first.

## Install

From the root of this repository:

For Claude Code on a POSIX-like shell:

```bash
mkdir -p "$HOME/.claude/skills"
dest="$HOME/.claude/skills/drift"
if [ -e "$dest" ] || [ -L "$dest" ]; then
  printf 'Already exists: %s\n' "$dest"
else
  ln -s "$PWD/drift" "$dest"
fi
```

Alternatively, copy this directory into a project's `.claude/skills/` directory.
Then invoke with `/drift <workspace | Argo CD app | cluster | account/region | "what drifted in prod">`.
