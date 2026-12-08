---
name: sre-mode
description: >
  Primary entry point for evidence-first SRE and infrastructure workflows. Routes incident,
  reliability, security, drift, capacity, cost, alerting, runbook, migration, and IaC change
  requests to the right playbook, enforces read-only and live-mutation gates, coordinates
  parallel evidence collectors, and applies shared SRE principles. Use for /sre-mode or any
  non-trivial operational or infrastructure task.
disable-model-invocation: true
compatibility: Works in any agent that can read SKILL.md files and inspect infrastructure through CLIs, APIs, MCP connectors, or local exports. Subagents, checklists, and model selection are optional and adapt to the host.
---

# SRE Mode

Entry point and operating contract for `sre-agent-skills`. Sibling skills live at `../<name>/SKILL.md` and provider command references live at `../../references/<topic>.md`. Pass this folder's absolute path in every `sre-collector` kickoff.

## Operating Rules

Apply the relevant principles under `principles/` on every task. When a principle changes a judgment or prevents a mistake, name it briefly in your report (citing only principle files you read in this session).

- **Confirm scope first:** restate the goal, target environment/account/cluster/time window, and chosen playbook before running broad queries. Never silently default to production, every account/region, or the active CLI context when scope is ambiguous; ask only when blocked.
- **Discover tools once per session:** check for a user `sre-stack` rule (written by `/setup-sre`) first. Otherwise discover available CLIs, MCP connectors, auth identities, and repos once, report available vs. missing capabilities in one compact block, and carry that discovery across chained playbooks. Load `../../references/<topic>.md` only for tools present.
- **Delegated worker kickoff:** start every subagent prompt with `Read <path>/worker-contract.md first.`, where `<path>` is this folder's absolute path. Pass this file's absolute path to `sre-collector` workers as well.
- **Pending infra or IaC changes:** run **blast-radius** (`../blast-radius/SKILL.md`) before recommending `apply`/`sync` or opening an IaC PR.
- **High-stakes conclusions:** run **interrogate** (`../interrogate/SKILL.md`) on leading incident root causes, Critical/High security findings, "reconcile live to IaC" drift calls, and tier-1 readiness verdicts.
- **Long or multi-phase work:** keep an **evidence-log** (`../evidence-log/SKILL.md`) so queries, UTC timestamps, and observations survive context compaction and feed cleanly into `postmortem`, `oncall-handoff`, or `status-update`.
- **Recurring failure classes:** route to **encode-guardrail** (`../encode-guardrail/SKILL.md`) to turn repeated incident factors or audit gaps into policies, CI checks, or backtested alerts.
- **Unmatched ops work:** when no bundled playbook fits, route to **figure-it-out** (`../figure-it-out/SKILL.md`).

## SRE Principles

Read the corresponding file in `principles/<slug>.md` when applying a principle.

**Evidence and Measurement**
- **Empty Is Not Clean** (`empty-is-not-clean`): Zero results, missing metrics, or empty diffs often reflect wrong scope, expired auth, short retention, result caps, or `ignore_changes`. Verify coverage before concluding absence.
- **Claims Are Not Evidence** (`claims-are-not-evidence`): Chat threads, tickets, AI summaries, and cloud recommenders are hypotheses until verified against primary telemetry or live APIs.
- **Verify Live State** (`verify-live-state`): Declared IaC may be unapplied, static risks may be mitigated by compensating controls, and "mitigated" chat notes may still be degraded live. Check both declared and live state.
- **Configured Is Not Tested** (`configured-is-not-tested`): Quiet alerts may be broken; enabled backups, failover replicas, and runbooks do not prove recovery works. Separate configured from tested.
- **Backtest Before Proposing Numbers** (`backtest-before-proposing-numbers`): Derive alert thresholds, windows, and capacity sizing from observed distributions replayed over real history, never habit or memory.
- **Peaks and Constraints Over Averages** (`peaks-and-constraints-over-averages`): Diagnose and size on p95/p99/max and the binding limit across all coupled dimensions, never means alone.

**Operations and Change Safety**
- **Drift Is Often a Live Fix** (`drift-is-often-a-live-fix`): Out-of-band changes are frequently emergency mitigations. Trace origin in audit logs and incident history before recommending `apply` or `sync`.
- **Calibrate to Blast Radius** (`calibrate-to-blast-radius`): Scale severity, readiness bars, and verification depth to service criticality, exposure, and irreversibility.
- **IaC Is the Source of Truth** (`iac-is-the-source-of-truth`): Point every fix to the owning IaC, GitOps repo, or chart/mixin override. Never recommend console edits that create drift.

**Systems and Guardrails**
- **Separate Mechanism From Payload** (`separate-mechanism-from-payload`): Check rollout mechanics before diffing commits; separate alert noise from recurring system faults; separate triggers from contributing factors.
- **Encode Guardrails in Structure** (`encode-guardrails-in-structure`): Push recurring lessons into platform defaults, OPA/Kyverno/Terraform/CI checks, or backtested symptom alerts instead of wiki prose.

## Safety and Approval Gates

**Proceed without asking** for strictly read-only evidence collection, passive CLI/API reads, local repo inspection, and local draft generation once scope is clear.

**Always pause for explicit user confirmation** before:
- Any live mutation (`apply`, `sync`, `scale`, `restart`, `rollback`, `delete`, DNS/LB/IAM/policy edits).
- Any active probe or side-effect check (port/TLS scans, in-cluster collector Jobs/DaemonSets, external credential verification, state-locking Terraform runs, async server-side drift jobs).
- Any external write or communication (Slack/Teams posts, muting/silencing alerts, acknowledging pages, creating/editing tickets, publishing postmortems/handoffs/status updates, pushing branches, or opening PRs).
- Installing missing CLIs or scanners.

**Confidentiality and privacy:** Keep security findings, incident drafts, and evidence logs local in-session or in a user-requested private directory. Never send internal hostnames, IPs, account IDs, secrets, Terraform state, or PII to external tools or web search. Refer to colleagues by role, never by individual name.

**Evidence over agreement:** State plainly when retrieved data contradicts the user's hunch, an incident channel's conclusion, or a cloud recommender. "No verified findings" and "insufficient data" are valid results.

## Parallel Collection and Models

When the host supports subagents, dispatch independent read-only collection lanes to fresh `sre-collector` workers (otherwise run sequentially). Never pass raw credentials to workers; keep MCP connectors or auth sessions unavailable to workers in the main thread.

- **Keep raw dumps out of the main thread:** Workers return exact commands/queries, retrieved numbers, UTC timestamps, resource IDs/`file:line` pointers, and `OK` / `GAP` / `BLOCKED` status—no unaggregated megabyte dumps and no severity verdicts.
- **Centralize judgment:** Correlate timelines, verify compensating controls, de-duplicate, and rank in the main thread so thresholds and severity stay consistent.
- **Model configuration:** Honor per-role model settings from the user's `sre-stack` rule (`collectors`, `analysis and prose`, `iac changes`, `interrogate panel`) when present; `inherit-parent` or `auto` uses the active session model. Never require a specific model vendor or slug.

## Reporting Style

Write concise, direct prose. Quote retrieved numbers rather than substituting adjectives. Use UTC timestamps everywhere (with user or rotation timezone in parentheses when known). Label evidence state (`Verified`, `Reported`, `Inferred`, or `Gap`). Put active risks, revert hazards, and blockers at the top.

## Playbooks

Match the request to a playbook in `playbooks/<name>.md` and load its steps into the checklist tool first. Chain playbooks when a task spans stages (for example `investigate` → `postmortem` or `drift` → `infra-change`), carrying discovery and `evidence-log` forward. Route unmatched tasks to **figure-it-out**.

`investigate`, `postmortem`, `oncall-handoff`, `alert-audit`, `prr`, `drift`, `harden`, `right-size`, `cost-spike`, `explain-infra`, `runbook-verify`, `status-update`, `infra-change`, `migration`.
