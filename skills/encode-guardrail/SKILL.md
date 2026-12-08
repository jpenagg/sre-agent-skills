---
name: encode-guardrail
description: >
  Turn postmortem action items, recurring PRR blockers, hardening findings, or drift hazards
  into structural guardrails (platform defaults, OPA/Kyverno policies, Terraform validation
  or CI checks, backtested symptom alerts) instead of more wiki or runbook prose. Use for
  /encode-guardrail, "prevent this class of outage", or "turn these postmortem items into
  checks".
disable-model-invocation: true
---

# Encode Guardrail

Stop repeating the same operational warning in runbooks and PR comments. Take a failure class (from a postmortem, `prr`, `harden`, `drift`, or `alert-audit`) and enforce it at the **highest structural layer** that works.

Read-only analysis by default; if the user asks to implement the guardrails as code, follow `../sre-mode/playbooks/infra-change.md` on a clean branch and never apply live without approval.

## Enforcement Ladder (highest wins)

Always try the top viable rung before falling back to a lower one:

1. **Safe-by-default platform / module:** change the shared Terraform module, Helm base chart, or deploy pipeline so the unsafe state is impossible or requires an explicit override (e.g., default private subnets, automatic canary rollback, mandatory `preStop` hook).
2. **Policy-as-code / admission control:** enforce at admission or plan time via Kyverno, OPA/Gatekeeper, Conftest, Checkov/Trivy custom rules, AWS SCP / GCP Org Policy, or Terraform `validation` / `check` blocks (e.g., forbid liveness probes hitting DB paths, require PDBs on HA deploys, block `0.0.0.0/0` on data ports, require pinned GitHub Action SHAs).
3. **CI / deploy gate:** automated pipeline check that fails loud before merge or rollout (e.g., pending DB migration check, `maxReplicas × pool_size` assertion, rendered manifest diff in PR, alert-rule unit tests via `promtool test rules`).
4. **Automated detection:** a backtested user-facing symptom or finite-limit alert routed to on-call (**Backtest Before Proposing Numbers**).
5. **Runbook / prose (last resort):** only when the failure cannot be prevented or gated mechanically—and must be specific, command-verified, and linked directly from the triggering alert.

## Steps

1. **Inventory the failure class.** Read the source postmortem(s), audit findings, or recurring incident history. Group individual symptoms into underlying **failure classes** (e.g., *"untested schema migration blocking rollback"*, *"public data store misconfiguration"*, *"missing outbound HTTP timeout"*).
2. **Check existing enforcement.** Inspect the repo's CI workflows, Terraform modules, admission policies, linters, and alert rules so you extend existing tooling instead of inventing a parallel stack.
3. **Pick the highest viable rung** for each failure class. Reject vague actions ("be more careful", "improve monitoring", "update docs") unless elevated to a concrete check.
4. **Design or implement + prove the guardrail catches the violation:**
   - If drafting recommendations only: return the guardrail table with exact target files/tools and a test case proving what it would reject.
   - If implementing on a branch: write the rule/check/module change **and** verify it fails on a synthetic or historical bad fixture and passes on the current valid config. Delete any redundant wiki/checklist prose that the executable check now replaces.
5. **Pause before pushing or applying** any policy to live clusters/accounts (especially admission controllers in `Enforce` mode—recommend `Audit` rollout first with blast-radius proof).

## Output

| # | Failure class | Source evidence | Rung | Enforcement mechanism | Target file / system | Verification proof (bad fixture fails / good passes) |
|---|---|---|---|---|---|---|
