# SRE Agent Skills

Evidence-first SRE and infrastructure agent workflows packaged as a composable plugin: one `/sre-mode` entry point, shared SRE principles, read-only parallel collectors (`sre-collector`), adversarial verification (`/interrogate`, `/blast-radius`), and operational playbooks.

Every workflow discovers and uses whatever tools exist in your environment (CLIs, MCP connectors, APIs, or local exports) without assuming a specific cloud, monitoring vendor, or access wrapper.

## Quick start

1. Run [`/setup-sre`](skills/setup-sre/SKILL.md) once to detect your CLIs, MCP connectors, production boundaries, and model roles, writing a local `sre-stack` rule.
2. Start any non-trivial SRE or infrastructure task with [`/sre-mode`](skills/sre-mode/SKILL.md):

```text
/sre-mode Why did checkout latency spike in staging around 14:20 UTC today?
/sre-mode Check Terraform and Argo CD drift in staging payments before we apply.
/sre-mode Run a PRR on checkout-api before next week's launch, then stress-test the verdict.
/sre-mode Take the accepted findings from that harden report and draft a minimal IaC PR.
```

`/sre-mode` matches your request to a playbook, loads its steps into a checklist, reuses toolbox discovery across chained workflows (`investigate` → `postmortem` → `oncall-handoff`), dispatches read-only `sre-collector` workers, and pulls in companion skills (`blast-radius`, `interrogate`, `evidence-log`, `encode-guardrail`) when a step calls for them.

## Playbooks

Routed automatically by `/sre-mode` (under [`skills/sre-mode/playbooks/`](skills/sre-mode/playbooks/)), and most can also be invoked directly as standalone slash commands:

| Playbook / Skill | What it does | Posture |
|---|---|---|
| [`investigate`](skills/investigate/SKILL.md) | Correlates alerts, metrics, logs, deploys, and incident channels into a UTC timeline and ranked hypotheses. | Read-only |
| [`postmortem`](skills/postmortem/SKILL.md) | Rebuilds timelines from system + human records, tests narratives against data, measures impact, and drafts blameless reviews. | Read-only / local draft |
| [`oncall-handoff`](skills/oncall-handoff/SKILL.md) | Surfaces shift landmines first (active issues, expiring silences, overrides, paused GitOps, maintenance) verified live. | Read-only / local draft |
| [`alert-audit`](skills/alert-audit/SKILL.md) | Audits firing/response history, resolves real routes, backtests proposed threshold/window changes, and finds coverage gaps. | Read-only |
| [`prr`](skills/prr/SKILL.md) | Reviews availability, scaling, dependencies, durability, deploy safety, observability, and operability before launch. | Read-only |
| [`drift`](skills/drift/SKILL.md) | Diffs IaC/GitOps against live state, filters controller noise, traces audit-log origin, and flags revert hazards first. | Read-only |
| [`harden`](skills/harden/SKILL.md) | Defensive security audit across network, IAM, cloud config, Kubernetes, images, secrets, IaC, and CI/CD. | Passive read-only; local confidential |
| [`right-size`](skills/right-size/SKILL.md) | Evaluates ≥ 14d (default 30d) p95/p99/max utilization against coupled limits, verified specs, prices, and commitments. | Read-only |
| [`cost-spike`](skills/cost-spike/SKILL.md) | Rapid billing/usage anomaly triage (NAT/cross-AZ transfer, cardinality/log floods, retry storms, orphaned storage, leftover scale-ups). | Read-only |
| [`explain-infra`](skills/explain-infra/SKILL.md) | Traces how traffic/data/auth flows across IaC + live state and *why* it is shaped that way from git/PR history, with a Mermaid diagram. | Read-only |
| [`runbook-verify`](skills/runbook-verify/SKILL.md) | Audits alert-linked runbooks passively against live state, dashboards, CLI flags, and GitOps pipelines before 3am. | Read-only |
| [`status-update`](skills/status-update/SKILL.md) | Drafts concise, jargon-free internal stakeholder, exec, or customer-safe status updates from verified telemetry only. | Read-only / local draft |
| [`infra-change`](skills/sre-mode/playbooks/infra-change.md) | Turns accepted findings into minimal, validated IaC PRs with drift check, `blast-radius` proof, and rollback plan. | Local branch only; gated before push/apply |
| [`migration`](skills/sre-mode/playbooks/migration.md) | Designs staged, verifiable infra migrations with rollback gates at every boundary. | Plan/IaC first; gated before live steps |

## Companion Skills

Called inside `/sre-mode` playbooks or invoked directly:

| Skill | Use it when |
|---|---|
| [`/sre-mode`](skills/sre-mode/SKILL.md) | Primary entry point for any non-trivial SRE or infra request. |
| [`/setup-sre`](skills/setup-sre/SKILL.md) | Detecting your local CLIs, MCPs, prod patterns, and model roles once into a user rule. |
| [`/figure-it-out`](skills/figure-it-out/SKILL.md) | No bundled playbook fits (DB/cluster upgrade, bespoke ops project); designs an auditable phased workflow. |
| [`/blast-radius`](skills/blast-radius/SKILL.md) | Evaluating a specific Terraform plan, Helm diff, IAM edit, or K8s change and verifying its core safety assumption on an L1–L5 evidence scale. |
| [`/interrogate`](skills/interrogate/SKILL.md) | Adversarial (optionally multi-model) check attempting to disprove a root cause, break a launch/migration plan, or catch false positives / revert hazards. |
| [`/evidence-log`](skills/evidence-log/SKILL.md) | Keeping an append-only UTC TSV trail of queries, observations, and decisions across long incidents or audits. |
| [`/encode-guardrail`](skills/encode-guardrail/SKILL.md) | Turning postmortem action items or recurring audit gaps into platform defaults, OPA/Kyverno/CI/Terraform checks, or backtested alerts instead of wiki prose. |

## SRE Principles

Eleven shared principles under [`skills/sre-mode/principles/`](skills/sre-mode/principles/) indexed in `/sre-mode` and applied across every workflow:

| Principle | Rule |
|---|---|
| [`empty-is-not-clean`](skills/sre-mode/principles/empty-is-not-clean.md) | Zero results, missing metrics, or clean diffs often indicate scope, auth, retention, truncation, or `ignore_changes` gaps. |
| [`claims-are-not-evidence`](skills/sre-mode/principles/claims-are-not-evidence.md) | Chat threads, tickets, AI summaries, and native recommenders are hypotheses until checked against primary data. |
| [`verify-live-state`](skills/sre-mode/principles/verify-live-state.md) | Reconcile declared IaC and chat statements against live runtime state and compensating controls. |
| [`configured-is-not-tested`](skills/sre-mode/principles/configured-is-not-tested.md) | Quiet alerts may be broken; backups and failover replicas without restore/failover evidence are configured, unverified. |
| [`backtest-before-proposing-numbers`](skills/sre-mode/principles/backtest-before-proposing-numbers.md) | Derive alert thresholds, windows, and capacity projections from observed distributions replayed against history. |
| [`peaks-and-constraints-over-averages`](skills/sre-mode/principles/peaks-and-constraints-over-averages.md) | Size and diagnose on p95/p99/max and binding limits across all coupled dimensions, never averages. |
| [`drift-is-often-a-live-fix`](skills/sre-mode/principles/drift-is-often-a-live-fix.md) | Trace origin before recommending `apply` or `sync`; out-of-band edits are often unbackported incident mitigations. |
| [`calibrate-to-blast-radius`](skills/sre-mode/principles/calibrate-to-blast-radius.md) | Scale severity, readiness bars, and proof depth to service tier, exposure, and irreversibility. |
| [`iac-is-the-source-of-truth`](skills/sre-mode/principles/iac-is-the-source-of-truth.md) | Point every fix to owning IaC, GitOps config, or rule overrides; never recommend console drift. |
| [`separate-mechanism-from-payload`](skills/sre-mode/principles/separate-mechanism-from-payload.md) | Isolate rollout mechanics from commits, alert bugs from system faults, and triggers from contributing factors. |
| [`encode-guardrails-in-structure`](skills/sre-mode/principles/encode-guardrails-in-structure.md) | Push recurring lessons up the enforcement ladder (platform defaults → policy/CI → alerts → runbooks). |

## Parallel Collector (`sre-collector`) & Worker Contract

[`agents/sre-collector.md`](agents/sre-collector.md) and [`skills/sre-mode/worker-contract.md`](skills/sre-mode/worker-contract.md) enforce one contract across every delegated lane: strictly read-only, secret/PII redaction, UTC timestamps, exact commands/queries, raw observations only (`OK` / `GAP` / `BLOCKED`), and no interactive user prompts. The main thread owns correlation, compensating-control verification, de-duplication, and ranking.

## Safety Posture

- **Read-only by default.** Diagnostic and audit workflows never mutate infrastructure, alerts, tickets, or chat channels.
- **Explicit gates on irreversible or external actions.** Live mutations (`apply`, `sync`, `scale`, `rollback`, `delete`), active probes/scanners, locking commands, external posts/tickets, and branch pushes/PRs pause for user confirmation.
- **Confidential and local.** Security findings, drafts, and evidence logs stay in-session or in a private local directory—never posted externally or committed automatically.
- Instructions guide agent behavior; pair them with appropriately scoped read-only credentials and host permissions.

## Installation

### As a plugin (Antigravity / Cursor / Claude Code)

This repository ships root [`plugin.json`](plugin.json), [`.cursor-plugin/plugin.json`](.cursor-plugin/plugin.json), and [`.claude-plugin/plugin.json`](.claude-plugin/plugin.json) exposing `./skills/` and `./agents/`.

- **Antigravity:** link or clone this repo into `~/.gemini/config/plugins/sre-agent-skills` (or `.agents/plugins/sre-agent-skills` for a single workspace):
  ```sh
  mkdir -p "$HOME/.gemini/config/plugins"
  ln -s "$PWD" "$HOME/.gemini/config/plugins/sre-agent-skills"
  ```
- **Cursor / Claude Code:** install via your host's plugin mechanism pointing at this repository, or symlink individual skills below.

### Standalone skill symlinks (Claude Code or any `SKILL.md` host)

From the root of your local checkout, link all skills (or pick the subset you want):

```sh
mkdir -p "$HOME/.claude/skills"
for dir in skills/*/; do
  skill="$(basename "$dir")"
  dest="$HOME/.claude/skills/$skill"
  if [ -e "$dest" ] || [ -L "$dest" ]; then
    printf 'Already exists: %s\n' "$dest"
  else
    ln -s "$PWD/$dir" "$dest"
  fi
done
```

## Validation

Run the repository validator locally (also enforced by CI in [`.github/workflows/validate.yml`](.github/workflows/validate.yml)):

```sh
python3 scripts/validate.py
```

## Repository Layout

```text
plugin.json
.cursor-plugin/plugin.json
.claude-plugin/plugin.json
agents/
  sre-collector.md
references/
  aws.md
  kubernetes.md
  iac-gitops.md
  observability.md
skills/
  sre-mode/
    SKILL.md
    worker-contract.md
    principles/
    playbooks/
  setup-sre/SKILL.md
  figure-it-out/SKILL.md
  blast-radius/SKILL.md
  interrogate/SKILL.md
  evidence-log/
  encode-guardrail/SKILL.md
  investigate/SKILL.md
  postmortem/SKILL.md
  oncall-handoff/SKILL.md
  alert-audit/SKILL.md
  prr/SKILL.md
  drift/SKILL.md
  harden/SKILL.md
  right-size/SKILL.md
  cost-spike/SKILL.md
  explain-infra/SKILL.md
  runbook-verify/SKILL.md
  status-update/SKILL.md
scripts/
  validate.py
```

## Background & Credits

- [Turning SRE Workflows into Agent Skills](https://jpena.dev/posts/sre-agent-skills/)
- **Inspiration:** The `/sre-mode` router, playbook dispatch, shared principles index, and delegated worker-contract architecture was directly inspired by [Lauren Tan (@poteto)](https://github.com/poteto)'s [pstack](https://github.com/cursor/plugins/tree/main/pstack) — reimagined and written from scratch for read-only, evidence-first SRE and infrastructure operations.

## License

[MIT](LICENSE)
