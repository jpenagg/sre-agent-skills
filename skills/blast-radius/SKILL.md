---
name: blast-radius
description: >
  Evaluates the operational impact of a proposed infrastructure, IaC, Kubernetes, IAM,
  network, or alert change beyond what git diff or terraform plan shows: surfaces forced
  replacements, live drift revert hazards, downtime, lockouts, and cross-service callers,
  and verifies the core safety assumption against live state or rendered config. Use for
  /blast-radius, "what could this terraform plan break", "is this helm diff safe", or
  reviewing a risky infra PR. Read-only.
disable-model-invocation: true
---

# Infra Blast Radius

Determine what a proposed infrastructure or configuration change can break *before* it reaches production. Repeating the list of modified resources is not enough—`terraform plan` and `git diff` already do that. Focus on hidden side effects: forced resource replacements, stateful downtime, unbackported live drift, connection draining, IAM/network lockouts, and downstream callers.

Read-only. Never apply, sync, or modify live infrastructure. Follow `../sre-mode/SKILL.md` (especially **Drift Is Often a Live Fix**, **Verify Live State**, and **Calibrate to Blast Radius**).

## Evidence Confidence Scale (L1–L5)

Every safety claim must state the exact verification level achieved—and where verification stopped:

| Level | Basis | Reliability |
|---|---|---|
| **L1 — Diff-only** | Inferred from reading the PR or HCL/YAML diff alone | Unproven; flag explicitly |
| **L2 — Source-cited** | Verified against module source, chart templates, provider schema, or exact `file:line` | Static only |
| **L3 — Rendered / planned** | Verified via rendered manifests (`helm template`, `kustomize build`) or non-locking `terraform plan -lock=false` | Shows planned mutations, not live drift |
| **L4 — Live-state verified** | Checked against live cloud/cluster APIs, attached ENIs, CloudTrail/IAM callers, parameter groups, PDBs, or live metrics | Strongest read-only proof |
| **L5 — Non-prod observed** | Observed cleanly in staging or an ephemeral environment matching prod topology | End-to-end verified |

## Steps

1. **Inspect the full change.** Read the PR diff, module/chart bumps, variable overrides, and rendered `plan`/`diff` output (using strictly non-locking, read-only modes; ask before any locking command).
2. **Check live drift in the same workspace or app.** Apply **Drift Is Often a Live Fix**: would applying this workspace overwrite an emergency mitigation or trigger an unrelated `-/+` replacement?
3. **Isolate the core safety assumption.** Identify the 1–2 load-bearing assumptions that must hold for the change to be safe (e.g., *"the modified RDS parameter is dynamic and requires no reboot"*, *"zero workloads invoked the removed IAM permission in the past 30 days"*, *"load balancer drain exceeds pod termination grace"*). Concentrate verification effort here.
4. **Check failure modes hidden from `plan` and `grep`:**
   - **Replacements & downtime:** immutable attributes forcing destroy/recreate (`-/+`), static DB parameters requiring reboot, single-AZ resizes, security group rule recreation dropping live flows.
   - **Cross-boundary dependencies:** cross-account IAM trusts, shared VPC/NAT/peering routes, shared ALB/Ingress/Gateway listeners, DNS TTLs, downstream consumers of renamed metrics, labels, alerts, or secret keys.
   - **Capacity, quotas & drain limits:** `maxReplicas × pool_size` vs. DB `max_connections`, subnet IP headroom during rolling surge, PDBs blocking voluntary drains, smaller instance types cutting EBS/network bandwidth or connection caps.
   - **Rollback asymmetry:** destructive DDL, Terraform state moves, removed secrets/keys, or immutable fields where `git revert` does not cleanly restore service.
   - **Automation triggers:** alerts driving autoscaling/failover/webhooks, or paused GitOps apps re-syncing unintended diffs.
5. **Verify the core safety assumption(s).** Run the read-only query, live API check, or template render that tests each assumption directly. Record the exact command, key output, and confidence level (`L1–L5`). If live tools are unavailable, mark **Unverified above L3** and name the exact check to run before apply.
6. **Optional adversarial pass:** For tier-1 or irreversible changes, follow with `../interrogate/SKILL.md`.

## Report

- **Effective change:** summary of explicit edits plus non-obvious side effects.
- **Core safety assumption(s):** each stated plainly with its **L1–L5 level** and exact command/output evidence (or `Unverified`).
- **Confirmed risks:** `file:line` or resource ID, failure mechanism, likelihood × impact, and safe sequencing/mitigation.
- **Ruled out:** risks checked and cleared, citing the evidence (do not mark cleared if live state was offline).
- **Rollback & pre-apply gate:** whether `git revert` is sufficient, any drift to backport first, and the cheapest verification check right before/after apply.
