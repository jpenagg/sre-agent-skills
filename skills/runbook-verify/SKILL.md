---
name: runbook-verify
description: >
  Audits operational runbooks (especially those linked from paging alerts) against live
  infrastructure, IaC, dashboards, and CLI realities to find stale namespaces, dead links,
  renamed metrics, invalid rollback/failover commands, missing escalation paths, and
  untested assumptions before an on-call responder hits them at 3am. Tool- and
  cloud-agnostic. Use for /runbook-verify, "audit our runbooks", "are our alert runbooks
  still accurate", or "check if this runbook is stale". Read-only.
compatibility: Requires an agent with read access to runbooks, alert definitions, IaC/repos, or live infrastructure through files, APIs, CLIs, or connectors. No specific cloud, shell, or subagent support is required.
---

# Runbook Verify

Check whether operational runbooks match actual production/staging reality *before* an on-call responder relies on them during an outage. Strictly read-only: never execute mutating commands from a runbook to "test" them—verify targets, syntax, permissions, and live objects passively.

Follow `../sre-mode/SKILL.md` (especially **Configured Is Not Tested**, **Verify Live State**, **Empty Is Not Clean**, and **Encode Guardrails in Structure**). Load `../../references/kubernetes.md`, `../../references/aws.md`, `../../references/observability.md`, and `../../references/iac-gitops.md` only for detected tools.

## Skill-Specific Rules

1. **Never execute mutating runbook steps.** Do not run restarts, rollbacks, failovers, `kubectl delete`, `terraform apply`, or scaling commands from a runbook. Validate them passively by checking that the target resource, namespace, context, CLI subcommand/flags, and IAM/RBAC permissions exist.
2. **Evidence for every defect.** Cite the exact `runbook:line` claim alongside the live/IaC value or error that contradicts it.
3. **Prioritize paging-alert runbooks.** Start with runbooks linked from active paging alerts and tier-1 services; state how many runbooks were skipped in large repos.
4. **No secret or PII leaks.** Flag any plaintext tokens, passwords, or personal contact info embedded in runbooks without printing the secret values.

## Step 1 — Scope & Inventory

Resolve target service(s), team, or runbook directory (`runbooks/`, `docs/ops/`, wiki, plus alert annotations/messages pointing to runbooks). Record per runbook: path/URL, linked paging alert(s) (or `orphaned — no alert links here`), last-modified git date, and stated owner. Also flag **paging alerts with broken or missing runbook links**.

## Step 2 — Verify Six Failure Modes

Fan out independent read-only checks via `sre-collector` (with `../sre-mode/worker-contract.md` kickoff) across runbooks and live/IaC state:

1. **Target & naming drift:** do referenced clusters, namespaces, deployments, StatefulSets, RDS identifiers, S3 buckets, Argo CD apps, queues, and service names still exist in IaC and live state?
2. **Telemetry & dashboard rot:** do referenced metric names and labels actually return data? Do dashboard/log-query/alert links resolve or match current label schemas?
3. **Command & flag validity:** are CLI commands syntactically valid for installed/current tool versions (deprecated flags, wrong subcommands, missing required wrappers/flags, dangerous unguarded commands lacking `--namespace` or target confirmation)?
4. **Rollback & mitigation accuracy:** does the documented rollback/failover path match the actual deploy pipeline (e.g., runbook says `helm rollback` while the service moved to Argo CD auto-sync, which will immediately revert a manual rollback)?
5. **Ownership & escalation:** does the named team, Slack channel, escalation policy, or dependency contact still exist and match the service catalog / paging tool?
6. **Completeness & safety under pressure:** does it separate **triage** (read-only confirm impact) from **mitigation** (blast-radius warning + verify-recovery check), and is it free of hardcoded secrets or stale temporary workarounds?

## Step 3 — Classify and Report

Rank by **3am outage hazard first**:

- **Broken / Dangerous:** would fail outright or cause harm if followed (wrong cluster/resource, manual `kubectl`/`helm` step defeated by GitOps auto-sync, invalid rollback path, missing paging runbook on a P1 alert, embedded secret).
- **Stale / Misleading:** outdated metric names, dead dashboard links, renamed namespaces, wrong team/channel, old architecture references.
- **Incomplete:** missing verification check after mitigation, missing rollback caveats, or no clear escalation path.
- **Verified:** targets, telemetry, and mitigation steps match live/IaC reality (state date verified).

```markdown
## Scope
<services/dirs audited, linked alert sources, live contexts checked, date UTC>

## Summary
<N runbooks audited: X Broken/Dangerous, Y Stale, Z Incomplete, W Verified; M paging alerts missing/broken runbook links>

## Findings
| # | Severity | Runbook (`file:line`) | Linked Alert(s) | Defect | Live / IaC Reality | Recommended Fix |
|---|---|---|---|---|---|---|

## Paging alerts with missing or broken runbook links
<alert name, route, missing/404 link>

## Orphaned runbooks
<runbooks no longer tied to any live service or alert>

## Not checked / gaps
<unreached wikis/dashboards, offline clusters, unverified permissions>
```

For recurring runbook rot (e.g., hardcoded URLs or manual steps that should be automated), suggest **encode-guardrail** (CI link/target checks or safe automation).
