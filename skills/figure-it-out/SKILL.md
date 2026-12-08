---
name: figure-it-out
description: >
  Designs an auditable, phased SRE workflow when no bundled playbook matches: database or
  cluster upgrades, cross-region failover prep, complex multi-system debugging, or bespoke
  operational projects. Scales verification rigor to blast radius, tracks checkpoints in an
  evidence log, and enforces live-mutation approval gates. Use for /figure-it-out or
  unmatched infrastructure tasks.
disable-model-invocation: true
---

# Figure It Out (Ad-Hoc SRE Playbook Designer)

When an infrastructure or reliability request does not match one of the bundled playbooks in `../sre-mode/playbooks/`, design a structured, auditable workflow before running broad queries or making changes.

## Start

Open a checklist starting with reading the SRE Principles index in `../sre-mode/SKILL.md`, followed by Stages 1 through 5 below.

## Stage 1 — Scope, Done Criteria, and Safety Gates

Ground against IaC and live state before committing:
- **Falsifiable done check:** an observable condition verified on telemetry, rendered plan, or live state (never "looks healthy").
- **Scope & criticality:** affected accounts, clusters, services, tier, and whether any step is a one-way door (**Calibrate to Blast Radius**).
- **Approval boundaries:** state clearly what runs read-only vs. every irreversible gate (live apply/sync, active probes, external posts, branch pushes) that pauses for explicit user approval.

Share the framing and approval gates once before starting a multi-stage run.

## Stage 2 — Phase Design

Break the task into small, independently verifiable stages ordered **highest-uncertainty-first**:
- Capture pre-change baselines and live snapshots first so verification reads as `before vs. after`.
- Identify independent read-only lanes safe to dispatch to fresh `sre-collector` workers (`worker-contract.md` kickoff) and keep inaccessible connectors in the main thread.
- Place a **blast-radius** (`../blast-radius/SKILL.md`) gate before any pending IaC/infra mutation and a **interrogate** (`../interrogate/SKILL.md`) pass on irreversible or tier-1 decisions.
- Copy the concrete phase steps into the checklist between Stage 3 and Stage 4.

## Stage 3 — Evidence-Driven Execution

Run each stage as a checkable step:
1. State the exact check or hypothesis before executing commands.
2. Gather primary data (**Verify Live State**, **Empty Is Not Clean**, **Claims Are Not Evidence**).
3. Record key checkpoints, pivots, and blockers in **evidence-log** (`../evidence-log/SKILL.md`).
4. Mark every stage outcome explicitly: `VERIFIED`, `NOT VERIFIED`, or `INCONCLUSIVE`. Never treat `INCONCLUSIVE` as a pass.
5. Pause immediately at any live-mutation or external-write boundary with the exact diff/plan and rollback path.

## Stage 4 — Trail Audit

Verify every pivotal number and claim in **evidence-log** resolves to a real command, query, or `file:line`, and ensure every `GAP` or `INCONCLUSIVE` row is carried into the final report.

## Stage 5 — Final Verification and Guardrails

Evaluate the full result against the Stage 1 done check. If the work surfaced a repeatable failure class or manual check, offer **encode-guardrail** (`../encode-guardrail/SKILL.md`).

**Output:** phased workflow designed, rigor rationale, **evidence-log** path, what is `VERIFIED` vs. `INCONCLUSIVE`/open, and any gated actions waiting on approval.
